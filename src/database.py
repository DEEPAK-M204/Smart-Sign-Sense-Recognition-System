import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "feedback_data.json")

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def save_to_database(entry):
    """Save a single feedback entry (dict) into the local JSON database."""
    data = []
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
    data.append(entry)
    with open(DB_PATH, "w") as f:
        json.dump(data, f, indent=4)

def load_database():
    """Load all feedback entries."""
    if not os.path.exists(DB_PATH):
        return []
    with open(DB_PATH, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []
