import streamlit as st
from database import SessionLocal, RevisionEntry


def autosave_revision(topic_id, summary_key, quiz_key, understanding_key):
    with SessionLocal() as session:
        summary = st.session_state.get(summary_key, "")
        quiz_notes = st.session_state.get(quiz_key, "")
        understanding = st.session_state.get(understanding_key, "Average")
        entry = RevisionEntry(
            topic_id=topic_id,
            summary=summary,
            understanding=understanding,
            quiz_notes=quiz_notes,
        )
        session.add(entry)
        session.commit()
        return True
