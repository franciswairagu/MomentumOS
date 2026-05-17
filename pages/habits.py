import streamlit as st
from datetime import date, timedelta
from database import SessionLocal, Habit, HabitEntry
from utils.charts import build_habit_chart


def show_habits():
    st.title("Habits")
    st.markdown("Track daily habits, consistency, and streaks with a simple habit builder.")

    with SessionLocal() as session:
        with st.expander("Create a habit"):
            name = st.text_input("Habit name", key="habit_name")
            description = st.text_area("Description", key="habit_description")
            if st.button("Add habit"):
                if name.strip():
                    session.add(Habit(name=name.strip(), description=description.strip() or None))
                    session.commit()
                    st.success("Habit added.")
                    st.experimental_rerun()
                else:
                    st.warning("Add a name for the habit.")

        habits = session.query(Habit).order_by(Habit.created_at.desc()).all()

        if not habits:
            st.info("Create a habit to track daily completion and streaks.")
            return

        for habit in habits:
            st.markdown(f"### {habit.name}")
            st.write(habit.description)
            today = date.today()
            existing_entry = session.query(HabitEntry).filter(HabitEntry.habit_id == habit.id, HabitEntry.entry_date == today).first()
            if existing_entry and existing_entry.completed:
                st.success("Completed today")
            elif st.button(f"Mark complete for today", key=f"complete_habit_{habit.id}"):
                if not existing_entry:
                    existing_entry = HabitEntry(habit_id=habit.id, entry_date=today, completed=True)
                    session.add(existing_entry)
                else:
                    existing_entry.completed = True
                habit.streak += 1
                session.commit()
                st.success("Habit marked complete.")
                st.experimental_rerun()

            entries = session.query(HabitEntry).filter(HabitEntry.habit_id == habit.id).order_by(HabitEntry.entry_date.desc()).all()
            streak_text = f"Streak: {habit.streak} days"
            st.caption(streak_text)
            if entries:
                completed_days = sum(1 for entry in entries if entry.completed)
                st.write(f"Consistency: {completed_days} days completed")
            st.markdown("---")

        st.subheader("Habit trends")
        st.plotly_chart(build_habit_chart(habits), use_container_width=True)
