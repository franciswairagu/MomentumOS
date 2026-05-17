import time
import streamlit as st
from datetime import datetime, date
from database import SessionLocal, FocusSession

WORK_MINUTES = 25
SHORT_BREAK = 5
LONG_BREAK = 15


def show_pomodoro():
    st.title("Pomodoro Timer")
    st.markdown("Use focus sessions, breaks, and productivity streaks to build deep work habits.")

    if "pomodoro_running" not in st.session_state:
        st.session_state.pomodoro_running = False
        st.session_state.pomodoro_start = None
        st.session_state.pomodoro_mode = "Work"
        st.session_state.pomodoro_duration = WORK_MINUTES * 60

    mode = st.selectbox("Session type", ["Work", "Short Break", "Long Break"], index=["Work", "Short Break", "Long Break"].index(st.session_state.pomodoro_mode))
    st.session_state.pomodoro_mode = mode

    if mode == "Work":
        st.session_state.pomodoro_duration = WORK_MINUTES * 60
    elif mode == "Short Break":
        st.session_state.pomodoro_duration = SHORT_BREAK * 60
    else:
        st.session_state.pomodoro_duration = LONG_BREAK * 60

    if st.button("Start"):
        st.session_state.pomodoro_running = True
        st.session_state.pomodoro_start = time.time()
    if st.button("Pause"):
        st.session_state.pomodoro_running = False
    if st.button("Reset"):
        st.session_state.pomodoro_running = False
        st.session_state.pomodoro_start = None

    if st.session_state.pomodoro_running and st.session_state.pomodoro_start:
        elapsed = int(time.time() - st.session_state.pomodoro_start)
        remaining = st.session_state.pomodoro_duration - elapsed
        if remaining <= 0:
            st.success("Session complete! 🎉")
            with SessionLocal() as session:
                session.add(
                    FocusSession(
                        session_type=st.session_state.pomodoro_mode,
                        duration_minutes=int(st.session_state.pomodoro_duration / 60),
                        completed=True,
                    )
                )
                session.commit()
            st.session_state.pomodoro_running = False
            st.session_state.pomodoro_start = None
            remaining = 0
        minutes = remaining // 60
        seconds = remaining % 60
        st.metric("Time remaining", f"{minutes:02d}:{seconds:02d}")
    else:
        st.info("Ready to start a focus session.")

    with SessionLocal() as session:
        today = date.today()
        weekly_sessions = session.query(FocusSession).filter(FocusSession.created_at >= datetime(today.year, today.month, today.day)).all()
        total_minutes = sum([item.duration_minutes for item in weekly_sessions])
        completed_sessions = len(weekly_sessions)

    st.markdown("---")
    st.subheader("Today’s focus")
    st.metric("Focus minutes", total_minutes)
    st.metric("Completed sessions", completed_sessions)
    st.info("Use the Pomodoro timer to build rhythm. Every session gets logged automatically.")
