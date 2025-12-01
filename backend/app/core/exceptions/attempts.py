from typing import Any
from .base import BaseAPIException, NotFoundException 


class AttemptNotFoundException(NotFoundException):
    def __init__(
        self,
        attempt_num: int,
        user_id: int,
        detail: str = "Attempt not found",
        **kwargs: Any
    ):
        detail = f"Attempt number {attempt_num} of user {user_id} not found"
        super().__init__(detail, **kwargs)