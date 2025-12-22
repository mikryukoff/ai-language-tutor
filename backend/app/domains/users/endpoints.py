from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.domains.users.services import UserService
from app.domains.users.schemas import UserSchema, UserCreate, AuthResponse, UserAuth
import app.core.exceptions.schemas as exc_models


router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": exc_models.UnauthorizedErrorModel,
            "description": "Authentication required"
        },
        status.HTTP_403_FORBIDDEN: {
            "model": exc_models.ForbiddenErrorModel, 
            "description": "Insufficient permissions"
        },
        status.HTTP_404_NOT_FOUND: {
            "model": exc_models.NotFoundErrorModel,
            "description": "User not found"
        },
        status.HTTP_409_CONFLICT: {
            "model": exc_models.ConflictErrorModel,
            "description": "Resource conflict"
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": exc_models.ValidationErrorResponseModel,
            "description": "Validation error in user data"
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": exc_models.BaseErrorResponseModel,
            "description": "Internal server error"
        }
    }
)


@router.post(
    "/registration",
    status_code=status.HTTP_201_CREATED,
    response_model=AuthResponse,
    summary="Create new user",
    description="Create a new user account and return access token"
)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Создать нового пользователя"""
    service = UserService(db)
    return await service.create_user(user_data)


@router.post(
    "/authorization",
    status_code=status.HTTP_200_OK,
    response_model=AuthResponse,
    summary="Authenticate user",
    description="Authenticate user with login and password"
)
async def authenticate_user(
    user_data: UserAuth,
    db: AsyncSession = Depends(get_db)
):
    """Авторизовать пользователя"""
    service = UserService(db)
    return await service.authenticate_user(user_data.login, user_data.password)


@router.get("/", response_model=List[UserSchema])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить всех пользователей"""
    service = UserService(db)
    return await service.get_all_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserSchema)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить пользователя по ID"""
    service = UserService(db)
    return await service.get_user_info(user_id)


@router.delete("/{user_id}", response_model=UserSchema)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Удалить пользователя по ID"""
    service = UserService(db)
    return await service.delete_user(user_id)


@router.delete("/")
async def delete_all_users(db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.delete_all_users()
