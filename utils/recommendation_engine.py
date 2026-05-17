import random
from datetime import date
from database import Topic


def recommend_topic(session, subject_id=None):
    query = session.query(Topic)
    if subject_id is not None:
        query = query.filter(Topic.subject_id == subject_id)
    topics = query.all()
    if not topics:
        return None

    weighted = []
    for topic in topics:
        days_old = (date.today() - topic.last_revised.date()).days if topic.last_revised else 999
        mastery = topic.mastery_score or 0.0
        revision_count = topic.revision_count or 0
        difficulty_weight = {"Easy": 1, "Medium": 2, "Hard": 3}.get(topic.difficulty, 2)
        score = (min(days_old, 30) / 30) * 3 + ((100 - mastery) / 100) * 4 + (1 / (revision_count + 1)) * 3 + difficulty_weight
        weighted.append((topic, score))

    weighted.sort(key=lambda value: value[1], reverse=True)
    pool = weighted[: min(len(weighted), 5)]
    selected = random.choice(pool)[0]
    reason = []
    if selected.last_revised is None or days_old > 14:
        reason.append("Not revised recently")
    if mastery < 60:
        reason.append("Low mastery score")
    if revision_count < 2:
        reason.append("Few revision sessions")
    reason_text = ", ".join(reason) or "Balanced priority topic"
    estimate = max(15, 10 + difficulty_weight * 5)
    return selected, reason_text, estimate
