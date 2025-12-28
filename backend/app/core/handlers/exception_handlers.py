from datetime import datetime
import uuid
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from app.core.exceptions.base import BaseAPIException
from app.core.exceptions.schemas import BusinessErrorResponseModel, ValidationErrorResponseModel
from app.core.logger import log_error


async def base_api_exception_handler(
    request: Request, 
    exc: BaseAPIException
) -> JSONResponse:
    """Обработчик для всех кастомных API исключений"""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    
    await log_error(request, exc, status_code=exc.status_code, request_id=request_id)

    content = BusinessErrorResponseModel(
        type=exc.__class__.__name__,
        message=exc.detail,
        status_code=exc.status_code,
        request_id=request_id,
        timestamp=datetime.now().isoformat(),
        details=exc.extra_data if hasattr(exc, 'extra_data') else None
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(content),
        headers={"X-Request-ID": request_id}
    )


async def validation_exception_handler(
    request: Request, 
    exc: RequestValidationError
) -> JSONResponse:
    """Обработчик для ошибок валидации Pydantic"""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    
    await log_error(request, exc, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, request_id=request_id)
    
    errors = []
    for error in exc.errors():
        errors.append({
            # Приводим элементы локации к строкам, чтобы соответствовать схеме ответа
            "loc": [str(part) for part in error["loc"]],
            "msg": error["msg"],
            "type": error["type"]
        })

    content = ValidationErrorResponseModel(
        type="ValidationError",
        message="Invalid input data",
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        request_id=request_id,
        timestamp=datetime.now().isoformat(),
        errors=errors
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=jsonable_encoder(content),
        headers={"X-Request-ID": request_id}
    )


async def global_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    """Глобальный обработчик для непредвиденных ошибок"""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    
    status_code = getattr(exc, 'status_code', status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    await log_error(request, exc, status_code=status_code, request_id=request_id)
    
    is_production = False
    detail = "Sorry, we have unexpected error on server." if is_production else str(exc)

    content = BusinessErrorResponseModel(
        type="InternalServerError",
        message=detail,
        status_code=status_code,
        request_id=request_id,
        timestamp=datetime.now().isoformat(),
        details=exc.extra_data if hasattr(exc, 'extra_data') else None
    )
    
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(content),
        headers={"X-Request-ID": request_id}
    )
