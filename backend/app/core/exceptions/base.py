from fastapi import HTTPException, status
from typing import Any


class BaseAPIException(HTTPException):
    """Базовое исключение для всех API ошибок"""
    def __init__(
        self,
        status_code: int,
        detail: str = None,
        headers: dict = None,
        **extra_data: Any
    ):
        super().__init__(
            status_code=status_code,
            detail=detail,
            headers=headers
        )

        self.extra_data = extra_data


class NotFoundException(BaseAPIException):
    def __init__(self, detail: str = "Not Found", **kwargs: Any):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            **kwargs
        )