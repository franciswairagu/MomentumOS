import streamlit as st
from datetime import date
from database import SessionLocal, Task


def show_tasks():
    st.title("Tasks")
    st.markdown("Track your study tasks, deadlines, and priorities with a simple task board.")

    with SessionLocal() as session:
        with st.expander("Add a task"):
            title = st.text_input("Title", key="task_title")
            description = st.text_area("Description", key="task_description")
            priority = st.selectbox("Priority", ["Low", "Medium", "High"], key="task_priority")
            due_date = st.date_input("Deadline", value=date.today(), key="task_due")
            if st.button("Create task"):
                if title.strip():
                    session.add(
                        Task(
                            title=title.strip(),
                            description=description.strip() or None,
                            priority=priority,
                            due_date=due_date,
                        )
                    )
                    session.commit()
                    st.success("Task created.")
                    st.experimental_rerun()
                else:
                    st.warning("Task title is required.")

        status_filter = st.selectbox("Filter by status", ["All", "Pending", "In Progress", "Completed"], key="task_filter")
        priority_filter = st.selectbox("Filter by priority", ["All", "Low", "Medium", "High"], key="priority_filter")

        query = session.query(Task)
        if status_filter != "All":
            query = query.filter(Task.status == status_filter)
        if priority_filter != "All":
            query = query.filter(Task.priority == priority_filter)

        tasks = query.order_by(Task.due_date.asc().nullslast()).all()

        if tasks:
            for task in tasks:
                with st.container():
                    cols = st.columns([4, 1, 1])
                    cols[0].markdown(f"**{task.title}**")
                    cols[1].success(task.priority)
                    cols[2].info(task.status)
                    st.write(task.description)
                    st.write(f"Due: {task.due_date}")
                    complete = st.button("Mark completed", key=f"complete_{task.id}")
                    if complete:
                        task.status = "Completed"
                        session.commit()
                        st.success("Task completed.")
                        st.experimental_rerun()
                    if st.button("Delete", key=f"delete_{task.id}"):
                        session.delete(task)
                        session.commit()
                        st.success("Task deleted.")
                        st.experimental_rerun()
                    st.markdown("---")
        else:
            st.info("No tasks match the current filters. Add new tasks above.")
