from app.core.database import Base
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String


class User(Base):
    __tablename__ = "users"

    login: Mapped[str] = mapped_column(String(30), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(128), nullable=False)
    grade: Mapped[int] = mapped_column(nullable=False)