from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ErrorDetailModel(BaseModel):
    """Детальная информация об ошибке валидации"""
    loc: List[str] = Field(
        ...,
        description="Location of the error",
        examples=[["body", "email"]]
    )
    msg: str = Field(
        ...,
        description="Error message",
        examples=["field required"]
    )
    type: str = Field(
        ...,
        description="Error type",
        examples=["value_error"]
    )


class BaseErrorResponseModel(BaseModel):
    """Базовая модель для ВСЕХ ошибок API"""
    type: str = Field(
        ...,
        description="Type of error",
        examples=["ValidationError"]
    )
    message: str = Field(
        ...,
        description="Human readable error message",
        examples=["Invalid input data"]
    )
    status_code: int = Field(
        ...,
        description="HTTP status code",
        examples=[422]
    )
    request_id: Optional[str] = Field(
        None,
        description="Request identifier",
        examples=["f949f1b1-76cd-4ce8-8cba-982f506378b4"],
    )
    timestamp: str = Field(
        ...,
        description="Timestamp in ISO format",
        examples=["2024-01-15T10:30:00Z"]
    )


class ValidationErrorResponseModel(BaseErrorResponseModel):
    """Специфичная модель для ошибок валидации"""
    errors: List[ErrorDetailModel] = Field(
        ...,
        description="Detailed validation errors"
    )


class BusinessErrorResponseModel(BaseErrorResponseModel):
    """Модель для бизнес-ошибок (UserAlreadyExists и т.д.)"""
    details: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional error details"
    )


class NotFoundErrorModel(BusinessErrorResponseModel):
    """Модель для 404 ошибок"""
    pass


class ConflictErrorModel(BusinessErrorResponseModel):
    """Модель для 409 ошибок (конфликты)"""
    pass


class UnauthorizedErrorModel(BusinessErrorResponseModel):
    """Модель для 401 ошибок"""
    pass


class ForbiddenErrorModel(BusinessErrorResponseModel):
    """Модель для 403 ошибок"""
    pass
