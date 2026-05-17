import plotly.express as px
import pandas as pd
from datetime import date, timedelta


def build_focus_trend(focus_sessions):
    if not focus_sessions:
        return px.line(pd.DataFrame({"Date": [], "Minutes": []}), x="Date", y="Minutes")
    rows = [{"Date": session.created_at.date(), "Minutes": session.duration_minutes} for session in focus_sessions]
    df = pd.DataFrame(rows)
    df = df.groupby("Date", as_index=False).sum()
    return px.line(df, x="Date", y="Minutes", markers=True, title="Focus Minutes Over Time")


def build_task_pie(tasks):
    if not tasks:
        return px.pie(names=["No tasks"], values=[1])
    df = pd.DataFrame(
        [{"Status": task.status or "Pending", "Count": 1} for task in tasks]
    )
    df = df.groupby("Status", as_index=False).count()
    return px.pie(df, names="Status", values="Count", title="Task status distribution")


def build_habit_chart(habits):
    if not habits:
        return px.bar(x=["No habits"], y=[0])
    df = pd.DataFrame(
        [{"Habit": habit.name, "Streak": habit.streak or 0} for habit in habits]
    )
    return px.bar(df, x="Habit", y="Streak", title="Habit Streaks", color="Habit")


def build_subject_summary(subjects):
    rows = []
    for subject in subjects:
        rows.append(
            {
                "Subject": subject.subject_name,
                "Topics": len(subject.topics),
            }
        )
    df = pd.DataFrame(rows)
    if df.empty:
        return px.bar(x=["No subject"], y=[0])
    return px.bar(df, x="Subject", y="Topics", title="Topics per Subject", color="Subject")


def build_revision_heatmap(topics):
    if not topics:
        return px.imshow([[0]], labels={"x": "Topic", "y": "Revision"})
    data = [
        [topic.topic_name, topic.revision_count] for topic in topics
    ]
    df = pd.DataFrame(data, columns=["Topic", "Revisions"])
    return px.bar(df, x="Topic", y="Revisions", title="Revision Count per Topic")
