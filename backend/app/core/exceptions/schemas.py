from pydantic import BaseModel, Field
from typing import Optional

class ErrorDetail(BaseModel):
    """Детальная информация об ошибке валидации"""
    loc: list[str] = Field(..., description="Location of the error")
    msg: str = Field(..., description="Error message")
    type: str = Field(..., description="Error type")

class BaseExceptionModel(BaseModel):
    """Базовая модель для всех исключений"""
    error: str = Field(..., description="Type of error")
    message: str = Field(..., description="Human readable error message")
    detail: Optional[str] = Field(None, description="Additional details")
    request_id: Optional[str] = Field(None, description="Request identifier for debugging")

#----------------------------------------------------------------------------------------#

class NotFoundExceptionModel(BaseExceptionModel):
    """Модель для 404 ошибок"""
    resource: Optional[str] = Field(None, description="Type of resource not found")
    resource_id: Optional[str] = Field(None, description="ID of resource not found")

class UserNotFoundExceptionModel(NotFoundExceptionModel):
    """Модель для ошибки 'пользователь не найден'"""
    pass

class ExerciseNotFoundExceptionModel(NotFoundExceptionModel):
    """Модель для ошибки 'упражнение не найдено'"""
    pass

class ProgressNotFoundExceptionModel(NotFoundExceptionModel):
    """Модель для ошибки 'прогресс не найден'"""
    pass

#----------------------------------------------------------------------------------------#

class AuthExceptionModel(BaseExceptionModel):
    """Базовая модель для ошибок аутентификации"""
    pass

class InvalidCredentialsExceptionModel(AuthExceptionModel):
    """Модель для неверных учетных данных"""
    pass

class TokenExpiredExceptionModel(AuthExceptionModel):
    """Модель для истекшего токена"""
    pass

class InsufficientPermissionsExceptionModel(AuthExceptionModel):
    """Модель для недостаточных прав доступа"""
    required_permissions: Optional[list[str]] = Field(None, description="Required permissions")

#----------------------------------------------------------------------------------------#

class ValidationExceptionModel(BaseExceptionModel):
    """Модель для ошибок валидации"""
    errors: Optional[list[ErrorDetail]] = Field(None, description="Detailed validation errors")
    field: Optional[str] = Field(None, description="Field that failed validation")

class RequestValidationErrorModel(ValidationExceptionModel):
    """Модель для ошибок валидации запроса"""
    pass

class BusinessValidationExceptionModel(ValidationExceptionModel):
    """Модель для ошибок бизнес-валидации"""
    rule: Optional[str] = Field(None, description="Business rule that was violated")

#----------------------------------------------------------------------------------------#

class ConflictExceptionModel(BaseExceptionModel):
    """Модель для конфликтующих операций (409)"""
    conflicting_resource: Optional[str] = Field(None, description="Type of conflicting resource")
    conflicting_field: Optional[str] = Field(None, description="Field that caused conflict")

class UserAlreadyExistsExceptionModel(ConflictExceptionModel):
    """Модель для уже существующего пользователя"""
    pass

class ExerciseAlreadyExistsExceptionModel(ConflictExceptionModel):
    """Модель для уже существующего упражнения"""
    pass

#----------------------------------------------------------------------------------------#

class RateLimitExceptionModel(BaseExceptionModel):
    """Модель для превышения лимита запросов (429)"""
    retry_after: Optional[int] = Field(None, description="Seconds to wait before retrying")
    limit: Optional[int] = Field(None, description="Request limit")
    period: Optional[str] = Field(None, description="Limit period (e.g., 'minute', 'hour')")

#----------------------------------------------------------------------------------------#

class ServerExceptionModel(BaseExceptionModel):
    """Модель для внутренних ошибок сервера (500)"""
    error_id: Optional[str] = Field(None, description="Internal error ID for support")
    timestamp: Optional[str] = Field(None, description="When the error occurred")

class DatabaseExceptionModel(ServerExceptionModel):
    """Модель для ошибок базы данных"""
    operation: Optional[str] = Field(None, description="Database operation that failed")

class ExternalServiceExceptionModel(ServerExceptionModel):
    """Модель для ошибок внешних сервисов"""
    service: Optional[str] = Field(None, description="External service that failed")
    endpoint: Optional[str] = Field(None, description="Endpoint that was called")