from app.core.database import Base
from sqlalchemy.orm import mapped_column, Mapped


class User(Base):
    __tablename__ = "users"

    login: Mapped[str] = mapped_column(nullable=False)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    grade: Mapped[int] = mapped_column(nullable=False)