import os
from datetime import datetime, date
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Boolean,
    Float,
    Date,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "productivity.db")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR, exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def timestamp():
    return datetime.now()


class Subject(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True)
    subject_name = Column(String(200), nullable=False, unique=True)
    created_at = Column(DateTime, default=timestamp)
    topics = relationship("Topic", back_populates="subject", cascade="all, delete")


class Topic(Base):
    __tablename__ = "topics"
    id = Column(Integer, primary_key=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    topic_name = Column(String(255), nullable=False)
    difficulty = Column(String(50), default="Medium")
    last_revised = Column(DateTime, default=None)
    revision_count = Column(Integer, default=0)
    mastery_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=timestamp)
    subject = relationship("Subject", back_populates="topics")
    notes = relationship("Note", back_populates="topic", cascade="all, delete")
    flashcards = relationship("Flashcard", back_populates="topic", cascade="all, delete")
    revisions = relationship("RevisionEntry", back_populates="topic", cascade="all, delete")


class Note(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    note_content = Column(Text, nullable=True)
    file_path = Column(String(500), nullable=True)
    tags = Column(String(250), nullable=True)
    created_at = Column(DateTime, default=timestamp)
    topic = relationship("Topic", back_populates="notes")


class Flashcard(Base):
    __tablename__ = "flashcards"
    id = Column(Integer, primary_key=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    difficulty = Column(String(50), default="Medium")
    next_review_date = Column(Date, default=date.today)
    created_at = Column(DateTime, default=timestamp)
    topic = relationship("Topic", back_populates="flashcards")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(String(25), default="Medium")
    due_date = Column(Date, nullable=True)
    status = Column(String(50), default="Pending")
    created_at = Column(DateTime, default=timestamp)


class FocusSession(Base):
    __tablename__ = "focus_sessions"
    id = Column(Integer, primary_key=True)
    session_type = Column(String(50), default="Work")
    duration_minutes = Column(Integer, default=0)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=timestamp)


class Habit(Base):
    __tablename__ = "habits"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    streak = Column(Integer, default=0)
    created_at = Column(DateTime, default=timestamp)
    entries = relationship("HabitEntry", back_populates="habit", cascade="all, delete")


class HabitEntry(Base):
    __tablename__ = "habit_entries"
    id = Column(Integer, primary_key=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False)
    entry_date = Column(Date, nullable=False)
    completed = Column(Boolean, default=False)
    habit = relationship("Habit", back_populates="entries")


class RevisionEntry(Base):
    __tablename__ = "revision_entries"
    id = Column(Integer, primary_key=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    summary = Column(Text, nullable=True)
    understanding = Column(String(50), default="Average")
    quiz_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=timestamp)
    topic = relationship("Topic", back_populates="revisions")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
