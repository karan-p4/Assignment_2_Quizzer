import sys
import time
from typing import List

from llm_client import (
    QuizQuestion,
    generate_quiz_questions,
    grade_short_answer,
)
from rag import load_corpus_embeddings, retrieve_top_k
from quiz_store import save_quiz, list_quizzes, load_quiz
from telemetry import log_request
import safety

# Cache corpus embeddings so we don't reload every time
_CORPUS_CACHE = None


def _get_corpus():
    global _CORPUS_CACHE
    if _CORPUS_CACHE is None:
        print("Loading RAG corpus (embeddings)...")
        _CORPUS_CACHE = load_corpus_embeddings()
        if not _CORPUS_CACHE:
            print(
                "WARNING: No embeddings found. "
                "Run build_corpus_embeddings() first or add docs in data/docs."
            )
    return _CORPUS_CACHE


def generate_quiz_flow():
    topic = input("Topic for the quiz (e.g., 'cubic splines'): ").strip()
    if not topic:
        print("Topic cannot be empty.")
        return

    if not safety.check_input_length(topic):
        print("Topic is too long. Please shorten your description.")
        return

    if safety.detect_prompt_injection(topic):
        print("Input looks like a prompt-injection attempt. Please rephrase.")
        return

    num_raw = input("How many questions? (default 5): ").strip()
    try:
        num_questions = int(num_raw) if num_raw else 5
    except ValueError:
        print("Invalid number, using default 5.")
        num_questions = 5

    qtype_raw = input("Type (mcq/short, default mcq): ").strip().lower()
    question_type = "short" if qtype_raw == "short" else "mcq"

    corpus = _get_corpus()
    print("Retrieving context from notes...")
    context_snippets: List[str] = retrieve_top_k(topic, corpus, k=5)

    print("\nCalling Gemini to generate quiz...\n")
    t0 = time.time()
    try:
        questions: List[QuizQuestion] = generate_quiz_questions(
            topic=topic,
            num_questions=num_questions,
            question_type=question_type,  # type: ignore
            context_snippets=context_snippets,
        )
        latency_ms = (time.time() - t0) * 1000.0
    except Exception as e:
        print("Error generating quiz:", e)
        log_request(
            pathway="rag",
            action="generate_quiz_error",
            latency_ms=None,
            extra={"topic": topic, "error": str(e)},
        )
        return

    # Log telemetry (we don't have token counts/cost here, so leave None)
    log_request(
        pathway="rag",
        action="generate_quiz",
        latency_ms=latency_ms,
        extra={
            "topic": topic,
            "num_questions": num_questions,
            "question_type": question_type,
        },
    )

    print("Generated Quiz:\n")
    for i, q in enumerate(questions, start=1):
        print(f"Q{i}. {q.question}")
        if q.type == "mcq" and q.options:
            for idx, opt in enumerate(q.options, start=1):
                print(f"   {idx}) {opt}")
        print()

    # Save the quiz
    path = save_quiz(questions)
    print(f"Quiz saved to: {path}")


def _ask_mcq(question: QuizQuestion) -> bool:
    """
    Ask an MCQ question, return True if correct, False otherwise.
    """
    if not question.options:
        print("Question is missing options; skipping.")
        return False

    print(question.question)
    for idx, opt in enumerate(question.options, start=1):
        print(f"  {idx}) {opt}")

    while True:
        answer = input("Your choice (number): ").strip()
        try:
            idx = int(answer)
            if 1 <= idx <= len(question.options):
                break
            else:
                print("Invalid choice, try again.")
        except ValueError:
            print("Please enter a number.")

    chosen = question.options[idx - 1]
    is_correct = chosen.strip() == question.correct_answer.strip()

    if is_correct:
        print("✅ Correct!")
    else:
        print("❌ Incorrect.")
        print(f"Correct answer: {question.correct_answer}")
    print(f"Explanation: {question.explanation}\n")

    return is_correct


def _ask_short(question: QuizQuestion) -> float:
    """
    Ask a short-answer question, grade via Gemini, return score (0–1).
    """
    print(question.question)
    student_answer = input("Your answer: ").strip()

    print("Grading your answer with Gemini...")
    t0 = time.time()
    try:
        result = grade_short_answer(
            question=question.question,
            reference_answer=question.correct_answer,
            student_answer=student_answer,
        )
        latency_ms = (time.time() - t0) * 1000.0
    except Exception as e:
        print("Error grading answer:", e)
        log_request(
            pathway="none",
            action="grade_short_answer_error",
            latency_ms=None,
            extra={"question": question.question, "error": str(e)},
        )
        return 0.0

    log_request(
        pathway="none",  # no RAG for grading here (you could change that)
        action="grade_short_answer",
        latency_ms=latency_ms,
        extra={"question": question.question, "score": result.score},
    )

    print(f"Score: {result.score:.2f}")
    print(f"Feedback: {result.feedback}")
    print(f"Reference answer: {question.correct_answer}")
    print(f"Explanation: {question.explanation}\n")

    return result.score


def take_quiz_flow():
    quizzes = list_quizzes()
    if not quizzes:
        print("No quizzes found. Generate one first.")
        return

    print("\nAvailable quizzes:")
    for i, name in enumerate(quizzes, start=1):
        print(f"{i}) {name}")

    choice_raw = input("Select quiz number: ").strip()
    try:
        choice = int(choice_raw)
        if not (1 <= choice <= len(quizzes)):
            raise ValueError
    except ValueError:
        print("Invalid selection.")
        return

    filename = quizzes[choice - 1]
    questions: List[QuizQuestion] = load_quiz(filename)

    print(f"\nLoaded quiz: {filename}")
    print(f"There are {len(questions)} questions.\n")

    total_mcq = 0
    correct_mcq = 0
    total_short = 0
    sum_short_scores = 0.0

    for idx, q in enumerate(questions, start=1):
        print(f"--- Question {idx} ---")
        if q.type == "mcq":
            total_mcq += 1
            if _ask_mcq(q):
                correct_mcq += 1
        else:
            total_short += 1
            score = _ask_short(q)
            sum_short_scores += score

    print("=== Quiz Summary ===")
    if total_mcq > 0:
        mcq_pct = 100 * correct_mcq / total_mcq
        print(f"MCQ: {correct_mcq}/{total_mcq} correct ({mcq_pct:.1f}%)")
    if total_short > 0:
        avg_short = sum_short_scores / total_short
        print(f"Short-answer: average score {avg_short:.2f} (0–1)")
    if total_mcq == 0 and total_short == 0:
        print("No questions in this quiz.")


def main():
    while True:
        print("\n=== Gemini Quizzer ===")
        print("1) Generate a quiz")
        print("2) Take a quiz")
        print("3) Exit")
        choice = input("Choice: ").strip()

        if choice == "1":
            generate_quiz_flow()
        elif choice == "2":
            take_quiz_flow()
        elif choice == "3":
            print("Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
