from datetime import date, timedelta


def schedule_next_review(flashcard, rating):
    weights = {
        "Easy": 7,
        "Medium": 3,
        "Hard": 1,
    }
    interval = weights.get(rating, 3)
    flashcard.next_review_date = date.today() + timedelta(days=interval)
    flashcard.difficulty = rating
    return flashcard
