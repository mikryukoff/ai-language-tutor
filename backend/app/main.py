from fastapi import FastAPI
from app.api.routes import api_router
from app.core.config import load_config
from app.core.exceptions import (
    BaseAPIException,
    UserNotFoundException,
    InvalidCredentialsException,
    UserAlreadyExistsException
)
from app.core.handlers import (
    base_api_exception_handler,
    validation_exception_handler,
    global_exception_handler
)
from fastapi.exceptions import RequestValidationError


config = load_config()

app = FastAPI(
    title=config.app.project_name,
    version=config.app.version,
)

# Регистрируем обработчики исключений
app.add_exception_handler(BaseAPIException, base_api_exception_handler)
app.add_exception_handler(UserNotFoundException, base_api_exception_handler)
app.add_exception_handler(InvalidCredentialsException, base_api_exception_handler)
app.add_exception_handler(UserAlreadyExistsException, base_api_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# Подключаем все роуты
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "English Learning Trainer API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}