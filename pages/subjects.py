import os
import streamlit as st
from datetime import datetime
from database import SessionLocal, Subject, Topic, Note
from utils.helpers import save_uploaded_file, format_datetime


def show_subjects():
    st.title("Subjects")
    st.markdown("Build out your subjects, topics, and notes for revision later.")

    with SessionLocal() as session:
        if st.button("Refresh Subjects"):
            st.experimental_rerun()

        subject_form = st.expander("Create a new subject")
        with subject_form:
            subject_name = st.text_input("Subject name")
            if st.button("Add subject") and subject_name.strip():
                existing = session.query(Subject).filter(Subject.subject_name == subject_name.strip()).first()
                if existing:
                    st.warning("A subject with that name already exists.")
                else:
                    session.add(Subject(subject_name=subject_name.strip()))
                    session.commit()
                    st.success("Subject added.")
                    st.experimental_rerun()

        subjects = session.query(Subject).order_by(Subject.created_at.desc()).all()

        if not subjects:
            st.info("Create your first subject above. Subjects organize topics and notes.")
            return

        subject_names = [subject.subject_name for subject in subjects]
        selected_subject_name = st.selectbox("Select Subject", subject_names)
        selected_subject = next((s for s in subjects if s.subject_name == selected_subject_name), None)

        if selected_subject:
            with st.expander("Add a topic"):
                topic_name = st.text_input("Topic name", key="topic_name")
                difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], key="topic_difficulty")
                if st.button("Add topic") and topic_name.strip():
                    topic = Topic(
                        subject_id=selected_subject.id,
                        topic_name=topic_name.strip(),
                        difficulty=difficulty,
                    )
                    session.add(topic)
                    session.commit()
                    st.success("Topic added to subject.")
                    st.experimental_rerun()

            topics = session.query(Topic).filter(Topic.subject_id == selected_subject.id).order_by(Topic.created_at.desc()).all()
            if not topics:
                st.warning("Add topics under this subject to save notes and revision entries.")
            else:
                note_search = st.text_input("Search notes", key="note_search")
                note_results = []

                for topic in topics:
                    st.markdown(f"### {topic.topic_name}  ")
                    st.write(f"Difficulty: **{topic.difficulty}** | Revised: {format_datetime(topic.last_revised)}")
                    notes = session.query(Note).filter(Note.topic_id == topic.id).order_by(Note.created_at.desc()).all()
                    if notes:
                        for note in notes:
                            if note_search and note_search.lower() not in ((note.note_content or "") + (note.tags or "") + (note.file_path or "")).lower():
                                continue
                            note_results.append(note)
                            with st.expander(f"Note {note.id} - {format_datetime(note.created_at)}"):
                                if note.note_content:
                                    st.write(note.note_content)
                                if note.tags:
                                    st.caption(f"Tags: {note.tags}")
                                if note.file_path:
                                    st.markdown(f"**Stored File:** {note.file_path}")
                                if st.button("Delete note", key=f"delete_note_{note.id}"):
                                    session.delete(note)
                                    session.commit()
                                    st.success("Note deleted.")
                                    st.experimental_rerun()
                    else:
                        st.info("No notes for this topic yet.")

                    with st.form(key=f"note_form_{topic.id}"):
                        st.write("Add revision note or upload a file")
                        note_text = st.text_area("Note content", key=f"note_text_{topic.id}")
                        tags = st.text_input("Tags (comma separated)", key=f"note_tags_{topic.id}")
                        uploaded_file = st.file_uploader("Upload TXT or PDF", type=["txt", "pdf"], key=f"upload_{topic.id}")
                        submitted = st.form_submit_button("Save note")
                        if submitted:
                            note_data = Note(topic_id=topic.id, note_content=note_text.strip() or None, tags=tags.strip() or None)
                            if uploaded_file is not None:
                                file_path = save_uploaded_file(uploaded_file)
                                note_data.file_path = file_path
                            session.add(note_data)
                            session.commit()
                            st.success("Note saved.")
                            st.experimental_rerun()

                if note_search and not note_results:
                    st.warning("No matching notes found for your search.")
