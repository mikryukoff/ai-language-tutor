from app.core.database import Base
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, Text, JSON, ForeignKey
from typing import Optional


class ReadingExercise(Base):
    __tablename__ = "reading_exercises"

    content: Mapped[str] = mapped_column(Text, nullable=False)
    questions: Mapped[Optional[JSON]] = mapped_column(JSON, nullable=True)
    
    # Связь с попытками (один ко многим)
    attempts: Mapped[list["Attempt"]] = relationship(back_populates="reading_exercise", cascade="all, delete-orphan")


class EssayExercise(Base):
    __tablename__ = "essay_exercises"

    essay_theme: Mapped[str] = mapped_column(Text, nullable=False)
    essay_rules: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Связь с попытками (один ко многим)
    attempts: Mapped[list["Attempt"]] = relationship(back_populates="essay_exercise", cascade="all, delete-orphan")


class ReadingResult(Base):
    __tablename__ = "reading_results"
    
    attempt_id: Mapped[int] = mapped_column(ForeignKey("attempts.id"), nullable=False)
    question: Mapped[str] = mapped_column(String(100), nullable=False)
    user_answer: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(nullable=False)
    ai_feedback: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Связь с попыткой (многие к одному)
    attempt: Mapped["Attempt"] = relationship(back_populates="reading_results")


class EssayResult(Base):
    __tablename__ = "essay_results"
    
    attempt_id: Mapped[int] = mapped_column(ForeignKey("attempts.id"), nullable=False)
    user_essay: Mapped[str] = mapped_column(Text, nullable=False)
    error_fragment: Mapped[str] = mapped_column(Text, nullable=False)
    error_type: Mapped[str] = mapped_column(String(50), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    correction: Mapped[str] = mapped_column(Text, nullable=True)
    
    # Связь с попыткой (многие к одному)
    attempt: Mapped["Attempt"] = relationship(back_populates="essay_results")