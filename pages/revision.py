import streamlit as st
from datetime import date
from sqlalchemy import func
from database import SessionLocal, Subject, Topic, RevisionEntry
from utils.recommendation_engine import recommend_topic
from utils.helpers import generate_quiz_prompts, summarize_text


def show_revision():
    st.title("Revision Workspace")
    st.markdown("Choose a topic manually or let the assistant recommend your next revision session.")

    with SessionLocal() as session:
        subjects = session.query(Subject).order_by(Subject.subject_name).all()
        subject_names = [s.subject_name for s in subjects] if subjects else []

        mode = st.radio("Revision mode", ["Manual", "Smart"], horizontal=True)

        selected_topic = None
        if mode == "Manual":
            if not subjects:
                st.warning("Add subjects and topics first in the Subjects page.")
                return
            selected_subject_name = st.selectbox("Subject", subject_names)
            selected_subject = next(s for s in subjects if s.subject_name == selected_subject_name)
            topics = session.query(Topic).filter(Topic.subject_id == selected_subject.id).order_by(Topic.created_at.desc()).all()
            topic_names = [topic.topic_name for topic in topics] if topics else []
            selected_topic_name = st.selectbox("Topic", topic_names)
            selected_topic = next((t for t in topics if t.topic_name == selected_topic_name), None)
        else:
            recommendation = recommend_topic(session)
            if recommendation:
                selected_topic, reason, estimate = recommendation
                st.success(f"Recommended Topic: {selected_topic.topic_name}")
                st.write(f"**Why:** {reason}")
                st.info(f"Estimated review time: {estimate} minutes")
            else:
                st.warning("No topics found yet. Add topics in the Subjects page.")
                return

        if selected_topic:
            st.markdown(f"### {selected_topic.topic_name}")
            st.write(f"Subject: {selected_topic.subject.subject_name}")
            st.write(f"Difficulty: {selected_topic.difficulty}")
            st.write(f"Last revised: {selected_topic.last_revised}")
            st.write(f"Revisions: {selected_topic.revision_count}")
            notes = session.query(RevisionEntry).filter(RevisionEntry.topic_id == selected_topic.id).order_by(RevisionEntry.created_at.desc()).all()

            st.markdown("---")
            if f"revision_summary_{selected_topic.id}" not in st.session_state:
                st.session_state[f"revision_summary_{selected_topic.id}"] = ""
            if f"revision_quiz_{selected_topic.id}" not in st.session_state:
                st.session_state[f"revision_quiz_{selected_topic.id}"] = ""
            if f"revision_understanding_{selected_topic.id}" not in st.session_state:
                st.session_state[f"revision_understanding_{selected_topic.id}"] = "Average"

            def save_revision():
                entry = RevisionEntry(
                    topic_id=selected_topic.id,
                    summary=st.session_state[f"revision_summary_{selected_topic.id}"],
                    understanding=st.session_state[f"revision_understanding_{selected_topic.id}"],
                    quiz_notes=st.session_state[f"revision_quiz_{selected_topic.id}"],
                )
                session.add(entry)
                selected_topic.last_revised = date.today()
                selected_topic.revision_count += 1
                mastery_delta = 1.5 if st.session_state[f"revision_understanding_{selected_topic.id}"] in ["Good", "Excellent"] else 0.8
                selected_topic.mastery_score = min(100.0, (selected_topic.mastery_score or 0) + mastery_delta)
                session.commit()
                st.success("Revision autosaved.")

            with st.expander("Revision session"):
                st.text_area(
                    "Write your revision summary",
                    key=f"revision_summary_{selected_topic.id}",
                    on_change=save_revision,
                    placeholder="Summarize the key ideas and connections...",
                    height=220,
                )
                st.text_area(
                    "Quick quiz prompts",
                    key=f"revision_quiz_{selected_topic.id}",
                    on_change=save_revision,
                    placeholder="Write questions you can test yourself with...",
                    height=180,
                )
                st.selectbox(
                    "How well do you understand this topic?",
                    ["Poor", "Average", "Good", "Excellent"],
                    key=f"revision_understanding_{selected_topic.id}",
                    on_change=save_revision,
                )
                if st.button("Generate study questions", key=f"generate_quiz_{selected_topic.id}"):
                    st.session_state[f"revision_quiz_{selected_topic.id}"] = generate_quiz_prompts(selected_topic.topic_name)
                    save_revision()

            if notes:
                st.markdown("### Past revision entries")
                for entry in notes[:5]:
                    st.write(f"**{entry.created_at.date()}** — {entry.understanding}")
                    st.write(entry.summary)
                    if entry.quiz_notes:
                        st.caption(entry.quiz_notes)
            else:
                st.info("No revision history yet for this topic.")
