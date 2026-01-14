import json
import os

QUESTIONS_FILE = os.path.join(os.path.dirname(__file__), "questions.json")

def load_questions():
    """
    Loads all questions from questions.json.
    This supports:
      - questions with evidence_url
      - questions without evidence_url (bulk Drive mapping)
    """

    if not os.path.exists(QUESTIONS_FILE):
        raise FileNotFoundError("questions.json not found inside rag/ folder")

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "questions" not in data:
        raise ValueError("questions.json must contain a top-level 'questions' array")

    return data["questions"]
