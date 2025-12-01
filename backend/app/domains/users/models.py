from app.core.database import Base
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)  # Добавляем primary key
    login: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(128), nullable=False)
    grade: Mapped[int] = mapped_column(nullable=False)
    
    # Связи
    attempts: Mapped[list["Attempt"]] = relationship(
        back_populates="user", 
        cascade="all, delete-orphan"
    )