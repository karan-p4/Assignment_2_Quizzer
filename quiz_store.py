import json
import os
from datetime import datetime
from typing import List

from llm_client import QuizQuestion

QUIZ_DIR = "data/quizzes"
RESULTS_DIR = "data/results"


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_quiz(questions: List[QuizQuestion], name: str | None = None) -> str:
    """
    Save a quiz to disk and return its file path.
    """
    os.makedirs(QUIZ_DIR, exist_ok=True)
    filename = name or f"quiz_{_timestamp()}.json"
    path = os.path.join(QUIZ_DIR, filename)

    data = [q.model_dump() for q in questions]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return path


def list_quizzes() -> list[str]:
    #Return a list of quiz filenames stored in data/quizzes.
    
    if not os.path.exists(QUIZ_DIR):
        return []
    return sorted(
        f for f in os.listdir(QUIZ_DIR) if f.lower().endswith(".json")
    )


def load_quiz(filename: str) -> List[QuizQuestion]:
    #Load a quiz file into a list of QuizQuestion objects.
    path = os.path.join(QUIZ_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return [QuizQuestion(**item) for item in data]
