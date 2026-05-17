import streamlit as st
from datetime import date
from database import SessionLocal, Subject, Topic, Flashcard
from utils.spaced_repetition import schedule_next_review


def show_flashcards():
    st.title("Flashcards")
    st.markdown("Create, review, and space your flashcards for better retention.")

    with SessionLocal() as session:
        subjects = session.query(Subject).order_by(Subject.subject_name).all()
        subject_names = [s.subject_name for s in subjects] if subjects else []

        if not subjects:
            st.warning("Add a subject and topic first in the Subjects page.")
            return

        selected_subject_name = st.selectbox("Subject", subject_names)
        selected_subject = next(s for s in subjects if s.subject_name == selected_subject_name)
        topics = session.query(Topic).filter(Topic.subject_id == selected_subject.id).all()
        topic_names = [topic.topic_name for topic in topics] if topics else []
        selected_topic_name = st.selectbox("Topic", topic_names)
        selected_topic = next((t for t in topics if t.topic_name == selected_topic_name), None)

        if selected_topic:
            with st.expander("Add a flashcard"):
                question = st.text_area("Question", key="flash_question")
                answer = st.text_area("Answer", key="flash_answer")
                difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], key="flash_difficulty")
                if st.button("Create flashcard"):
                    if question.strip() and answer.strip():
                        session.add(
                            Flashcard(
                                topic_id=selected_topic.id,
                                question=question.strip(),
                                answer=answer.strip(),
                                difficulty=difficulty,
                                next_review_date=date.today(),
                            )
                        )
                        session.commit()
                        st.success("Flashcard created.")
                        st.experimental_rerun()
                    else:
                        st.warning("Please add both question and answer.")

            due_cards = session.query(Flashcard).filter(Flashcard.topic_id == selected_topic.id).order_by(Flashcard.next_review_date).all()
            if due_cards:
                index = st.session_state.get("flashcard_index", 0)
                if index >= len(due_cards):
                    index = 0
                card = due_cards[index]
                st.markdown(f"### Flashcard {index + 1} of {len(due_cards)}")
                st.write(card.question)
                if st.button("Show answer"):
                    st.session_state["show_answer"] = True
                if st.session_state.get("show_answer"):
                    st.success(card.answer)
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Easy"):
                        schedule_next_review(card, "Easy")
                        session.commit()
                        st.success("Marked easy. Next review scheduled.")
                        st.session_state["show_answer"] = False
                        st.session_state["flashcard_index"] = (index + 1) % len(due_cards)
                        st.experimental_rerun()
                with col2:
                    if st.button("Medium"):
                        schedule_next_review(card, "Medium")
                        session.commit()
                        st.success("Marked medium.")
                        st.session_state["show_answer"] = False
                        st.session_state["flashcard_index"] = (index + 1) % len(due_cards)
                        st.experimental_rerun()
                with col3:
                    if st.button("Hard"):
                        schedule_next_review(card, "Hard")
                        session.commit()
                        st.success("Marked hard.")
                        st.session_state["show_answer"] = False
                        st.session_state["flashcard_index"] = (index + 1) % len(due_cards)
                        st.experimental_rerun()

                st.markdown("---")
                st.write(f"Next review date: {card.next_review_date}")
            else:
                st.info("No flashcards for this topic yet. Add your first flashcard above.")
