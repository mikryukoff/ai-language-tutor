from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey
from app.core.database import Base
import datetime
from typing import Optional


class Attempt(Base):
    __tablename__ = "attempts"

    attempt_num: Mapped[int] = mapped_column(nullable=False)
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, nullable=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    # Связи с упражнениями (каждая попытка может иметь оба типа упражнений)
    reading_exercise_id: Mapped[Optional[int]] = mapped_column(ForeignKey("reading_exercises.id"), nullable=True)
    essay_exercise_id: Mapped[Optional[int]] = mapped_column(ForeignKey("essay_exercises.id"), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="attempts")
    reading_exercise: Mapped[Optional["ReadingExercise"]] = relationship(back_populates="attempts")
    essay_exercise: Mapped[Optional["EssayExercise"]] = relationship(back_populates="attempts")
    
    # Связи с результатами
    reading_results: Mapped[list["ReadingResult"]] = relationship(back_populates="attempt", cascade="all, delete-orphan", lazy="selectin")
    essay_results: Mapped[list["EssayResult"]] = relationship(back_populates="attempt", cascade="all, delete-orphan", lazy="selectin")