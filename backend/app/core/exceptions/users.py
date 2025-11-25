from .base import NotFoundException
from typing import Any, Optional
from app.core.exceptions.base import BaseAPIException
from fastapi import status


class UserNotFoundException(NotFoundException):
    def __init__(self, user_id: Optional[int] = None, **kwargs: Any):
        detail = f"User with id {user_id} doesn't exist." if user_id else "User not found"
        super().__init__(detail=detail, **kwargs)


class UserAlreadyExistsException(BaseAPIException):
    def __init__(self, login: str, **kwargs: Any):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User with login '{login}' already exists",
            **kwargs
        )