import csv
import os
from datetime import datetime

BASE_DIR      = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FEEDBACK_FILE = os.path.join(BASE_DIR, "data", "feedback.csv")

os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)
if not os.path.exists(FEEDBACK_FILE):
    with open(FEEDBACK_FILE, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "predicted_label", "correct_label", "notes"])

def save_feedback(predicted_label, correct_label, notes=""):
    """Save user feedback to CSV"""
    with open(FEEDBACK_FILE, mode='a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), predicted_label, correct_label, notes])
    print(f"✅ Feedback saved: predicted={predicted_label}, correct={correct_label}")
