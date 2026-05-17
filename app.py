import streamlit as st
from streamlit_option_menu import option_menu

from database import init_db
from pages.dashboard import show_dashboard
from pages.subjects import show_subjects
from pages.revision import show_revision
from pages.flashcards import show_flashcards
from pages.tasks import show_tasks
from pages.pomodoro import show_pomodoro
from pages.habits import show_habits
from pages.analytics import show_analytics
from pages.settings import show_settings

st.set_page_config(
    page_title="Productivity Revision OS",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"

with st.sidebar:
    st.markdown("# 📘 Study Companion")
    st.markdown("Modern productivity, revision, and study flows.")
    selected = option_menu(
        menu_title=None,
        options=[
            "Dashboard",
            "Subjects",
            "Revision",
            "Flashcards",
            "Tasks",
            "Pomodoro",
            "Habits",
            "Analytics",
            "Settings",
        ],
        icons=[
            "house",
            "book",
            "lightning",
            "cards",
            "check2-circle",
            "clock",
            "clipboard-check",
            "bar-chart",
            "gear",
        ],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "#0e1117"},
            "icon": {"color": "#8ab4f8", "font-size": "18px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "0px",
                "color": "#d6d8de",
                "padding": "10px 16px",
            },
            "nav-link-selected": {"background-color": "#1f2937", "color": "#ffffff"},
        },
    )

if selected == "Dashboard":
    show_dashboard()
elif selected == "Subjects":
    show_subjects()
elif selected == "Revision":
    show_revision()
elif selected == "Flashcards":
    show_flashcards()
elif selected == "Tasks":
    show_tasks()
elif selected == "Pomodoro":
    show_pomodoro()
elif selected == "Habits":
    show_habits()
elif selected == "Analytics":
    show_analytics()
else:
    show_settings()
