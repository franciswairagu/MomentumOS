import streamlit as st
import os
from database import DB_PATH


def show_settings():
    st.title("Settings")
    st.markdown("Manage app settings, workspace details, and database information.")

    st.write("**Database location**")
    st.code(DB_PATH)

    st.write("**Theme**")
    st.info("Streamlit theme settings can be updated in `.streamlit/config.toml` to enable a polished dark mode.")

    st.write("**About**")
    st.write(
        "This study assistant is built with Streamlit, SQLite, and Plotly. "
        "It is designed to help you create subjects, revise intelligently, build flashcards, and track productivity."
    )

    st.markdown("---")
    st.write("**Run command**")
    st.code("streamlit run app.py")
    st.write("Add new modules or customize the UI by editing `pages/` and `utils/` files.")
