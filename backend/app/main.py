from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from app.api.routes import api_router
from app.core.config import load_config
from app.core.exceptions import BaseAPIException
from app.core.handlers import (
    base_api_exception_handler,
    validation_exception_handler,
    global_exception_handler
)
from contextlib import asynccontextmanager


config = load_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting application...")
    yield
    # Shutdown
    print("Shutting down application...")


app = FastAPI(
    title=config.app.project_name,
    version=config.app.version,
    lifespan=lifespan,
)

# Регистрируем обработчики исключений
app.add_exception_handler(BaseAPIException, base_api_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# Подключаем роутер API
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": config.app.project_name}