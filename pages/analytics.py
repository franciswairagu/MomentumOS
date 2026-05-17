import streamlit as st
from datetime import date, timedelta
from sqlalchemy import func
from database import SessionLocal, Subject, Topic, Task, FocusSession, Habit, Flashcard
from utils.charts import build_focus_trend, build_task_pie, build_subject_summary, build_habit_chart


def show_analytics():
    st.title("Analytics")
    st.markdown("Review your productivity metrics, revision trends, and performance insights.")

    with SessionLocal() as session:
        subjects = session.query(Subject).all()
        topics = session.query(Topic).all()
        tasks = session.query(Task).all()
        focus_sessions = session.query(FocusSession).all()
        habits = session.query(Habit).all()
        flashcards = session.query(Flashcard).all()

        completed_tasks = sum(1 for task in tasks if task.status == "Completed")
        completion_rate = int((completed_tasks / len(tasks)) * 100) if tasks else 0
        focus_time = sum(session.duration_minutes for session in focus_sessions)
        topic_revision_count = sum(topic.revision_count for topic in topics)

    st.metric("Task completion", f"{completion_rate}%")
    st.metric("Focus minutes", focus_time)
    st.metric("Topics revised", topic_revision_count)
    st.metric("Flashcards", len(flashcards))

    st.markdown("---")
    st.subheader("Study performance charts")
    if subjects:
        st.plotly_chart(build_subject_summary(subjects), use_container_width=True)
    if focus_sessions:
        st.plotly_chart(build_focus_trend(focus_sessions), use_container_width=True)
    if tasks:
        st.plotly_chart(build_task_pie(tasks), use_container_width=True)
    if habits:
        st.plotly_chart(build_habit_chart(habits), use_container_width=True)

    st.markdown("---")
    st.write("### Weekly study score")
    score = min(100, completion_rate + int(focus_time / 5) + topic_revision_count)
    st.progress(score / 100)
    st.write(f"Estimated productivity score for this week: **{score} / 100**")
