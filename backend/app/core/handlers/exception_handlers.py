import uuid
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions.base import BaseAPIException
from app.core.logger import log_error


async def base_api_exception_handler(
    request: Request, 
    exc: BaseAPIException
) -> JSONResponse:
    """Обработчик для всех кастомных API исключений"""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    
    await log_error(request, exc, status_code=exc.status_code, request_id=request_id)
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "type": exc.__class__.__name__,
                "message": exc.detail,
                "status_code": exc.status_code,
                "request_id": request_id
            }
        },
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
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "type": "ValidationError",
                "message": "Invalid input data",
                "errors": errors,
                "request_id": request_id
            }
        },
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
    detail = "Internal server error" if is_production else str(exc)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "type": "InternalServerError",
                "message": "Sorry, we have unexpected error on server.",
                "detail": detail,
                "request_id": request_id
            }
        },
        headers={"X-Request-ID": request_id}
    )
