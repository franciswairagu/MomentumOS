# Productivity Revision App

A modular Streamlit web app for intelligent study planning, note management, revision tracking, and productivity analytics.

## Features

- Subjects, topics, and notes management
- Smart revision recommendations
- Revision workspace with autosave
- Flashcard system with spaced repetition
- Task management and deadline tracking
- Pomodoro focus timer and session history
- Habit tracker with streaks and consistency charts
- Analytics dashboard with Plotly visualizations
- Lightweight AI helpers for study tips, quiz prompts, and summaries

## Installation

1. Create a Python environment:

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
streamlit run app.py
```

## Database

The app uses SQLite and stores data in `data/productivity.db`.
The database and required tables are created automatically on first run.

## Project Structure

```
productivity_revision_app/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── pages/
├── utils/
├── assets/
└── data/
```

## Future Improvements

- Add user authentication
- Add file preview for uploaded notes
- Improve timer countdown animation
- Add cross-device sync
- Add more AI-powered study assistance

## Run Command

```bash
streamlit run app.py
```
