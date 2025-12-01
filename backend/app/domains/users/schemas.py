from pydantic import BaseModel
from typing import Annotated, Optional
from pydantic import Field, field_validator


class UserSchema(BaseModel):
    login: Annotated[str, Field(min_length=5, max_length=20)]

    model_config = {'from_attributes': True}

    @field_validator("login")
    @classmethod
    def validate_username(cls, value: str) -> str:
        """Проверка имени пользователя"""
        # Пример: запрет специальных символов
        if not value.isalnum():
            raise ValueError("Username must be alphanumeric")
        return value


class UserAuth(UserSchema):
    password: Annotated[str, Field(min_length=8, max_length=50)]

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Проверка сложности пароля"""
        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain at least one digit")
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain at least one uppercase letter")
        return value


class UserCreate(UserSchema):
    grade: Annotated[int, Field()]
    password: Annotated[str, Field(min_length=8, max_length=50)]

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Проверка сложности пароля"""
        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain at least one digit")
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain at least one uppercase letter")
        return value

    @field_validator("grade")
    @classmethod
    def validate_role(cls, value: int) -> int:
        """Проверка допустимых значений класса"""
        if value not in range(1, 12):
            raise ValueError("Invalid grade. Allowed: 1 < grade < 12")
        return value


class UserInDB(UserSchema):
    grade: Annotated[int, Field()]
    hashed_password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class AuthResponse(BaseModel):
    user: UserInDB
    access_token: str
    token_type: str