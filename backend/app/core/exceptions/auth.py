from .base import BaseAPIException
from typing import Any
from fastapi import status


class AuthException(BaseAPIException):
    """Базовое исключение для ошибок аутентификации"""
    def __init__(self, detail: str = "Authentication error", **kwargs: Any):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            **kwargs
        )


class InvalidCredentialsException(AuthException):
    def __init__(self, detail: str = "Invalid email or password", **kwargs: Any):
        super().__init__(detail=detail, **kwargs)


class TokenExpiredException(AuthException):
    def __init__(self, detail: str = "Token has expired", **kwargs: Any):
        super().__init__(detail=detail, **kwargs)


class InvalidTokenException(AuthException):
    def __init__(self, detail: str = "Invalid token", **kwargs: Any):
        super().__init__(detail=detail, **kwargs)


class InsufficientPermissionsException(BaseAPIException):
    def __init__(self, detail: str = "Insufficient permissions", **kwargs: Any):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            **kwargs
        )