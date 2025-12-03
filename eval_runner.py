import json
from typing import Any, Dict

from llm_client import QuizQuestion
# from rag import load_corpus_embeddings, retrieve_top_k
# from llm_client import generate_quiz_questions


def run_generate_quiz_test(test: Dict[str, Any]) -> bool:
    print(f"[TODO] Implement run_generate_quiz_test for {test['id']}")
    return False  # mark as failed until implemented


def main():
    with open("tests.json", "r", encoding="utf-8") as f:
        tests = json.load(f)

    passed = 0
    total = len(tests)

    for test in tests:
        mode = test.get("mode")
        if mode == "generate_quiz":
            ok = run_generate_quiz_test(test)
        else:
            print(f"[WARN] Unknown test mode: {mode}")
            ok = False

        if ok:
            passed += 1

    if total == 0:
        print("No tests found in tests.json")
    else:
        rate = 100 * passed / total
        print(f"Passed {passed}/{total} tests ({rate:.1f}%)")


if __name__ == "__main__":
    main()
