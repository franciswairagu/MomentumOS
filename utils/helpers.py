import os
from datetime import datetime
import random

QUOTES = [
    "Progress is better than perfection.",
    "Study smarter, not harder.",
    "A little bit every day adds up to a lot.",
    "Focus on the process, not just the results.",
]

TIPS = [
    "Break your revision into short focused blocks.",
    "Turn your notes into quick self-test questions.",
    "Review older topics before adding new ones.",
    "Use flashcards for active recall and retention.",
]

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "uploads")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR, exist_ok=True)


def format_datetime(value):
    if value is None:
        return "Not revised yet"
    return value.strftime("%Y-%m-%d %H:%M")


def get_motivational_quote():
    return random.choice(QUOTES)


def generate_ai_study_tip():
    return random.choice(TIPS)


def generate_quiz_prompts(topic_name):
    return (
        f"1. What is the core idea behind {topic_name}?\n"
        f"2. How would you explain {topic_name} in simple terms?\n"
        f"3. What are 3 important points to remember about {topic_name}?"
    )


def summarize_text(text):
    return text[:280] + "..." if len(text) > 280 else text


def save_uploaded_file(uploaded_file):
    filename = uploaded_file.name
    safe_path = os.path.join(UPLOAD_DIR, filename)
    with open(safe_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return safe_path
