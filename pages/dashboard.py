import streamlit as st
from datetime import date
from sqlalchemy import func
from database import SessionLocal, Subject, Topic, Task, FocusSession, Habit, Flashcard, RevisionEntry
from utils.charts import build_focus_trend, build_task_pie, build_habit_chart, build_subject_summary
from utils.helpers import get_motivational_quote, generate_ai_study_tip


def show_dashboard():
    st.title("Dashboard")
    st.markdown("A central view for your daily study progress, focus analytics, and task health.")

    with SessionLocal() as session:
        subject_count = session.query(func.count(Subject.id)).scalar()
        topic_count = session.query(func.count(Topic.id)).scalar()
        task_count = session.query(func.count(Task.id)).scalar()
        focus_minutes = session.query(func.sum(FocusSession.duration_minutes)).scalar() or 0
        habit_count = session.query(func.count(Habit.id)).scalar()
        flashcard_count = session.query(func.count(Flashcard.id)).scalar()
        revision_count = session.query(func.count(RevisionEntry.id)).scalar()

        st.metric("Subjects", subject_count, delta=None)
        st.metric("Topics", topic_count, delta=None)
        st.metric("Tasks", task_count, delta=None)
        st.metric("Focus Minutes", focus_minutes, delta=None)

        subjects = session.query(Subject).all()
        focus_history = session.query(FocusSession).order_by(FocusSession.created_at).all()
        tasks = session.query(Task).all()
        habits = session.query(Habit).all()

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Study Snapshot")
        st.write(
            "Track your revision pace, recent progress, and focus sessions in one place. "
            "Use this dashboard to stay on top of your study goals."
        )
        if subjects:
            st.plotly_chart(build_subject_summary(subjects), use_container_width=True)
        else:
            st.info("Add subjects and topics in the Subjects page to start tracking your study progress.")

    with right:
        st.subheader("AI Study Tip")
        st.info(generate_ai_study_tip())
        st.subheader("Motivation")
        st.success(get_motivational_quote())

    st.markdown("---")
    chart_cols = st.columns(2)
    with chart_cols[0]:
        st.subheader("Focus Trend")
        st.plotly_chart(build_focus_trend(focus_history), use_container_width=True)
    with chart_cols[1]:
        st.subheader("Task Completion")
        st.plotly_chart(build_task_pie(tasks), use_container_width=True)

    st.markdown("---")
    st.subheader("Habit Consistency")
    st.plotly_chart(build_habit_chart(habits), use_container_width=True)
    st.caption(f"Updated: {date.today().isoformat()}")
