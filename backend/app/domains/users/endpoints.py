from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.domains.users.services import UserService
from app.domains.users.schemas import UserSchema, UserCreate

from app.core.exceptions import UserAlreadyExistsException, InvalidCredentialsException


router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "/",
    response_model=UserSchema,
)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Создать нового пользователя"""
    service = UserService(db)
    return await service.create_user(user_data)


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
    user_info = await service.get_user_info(user_id)
    
    if "message" in user_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=user_info["message"]
        )
    
    return user_info


@router.get("/{user_id}/profile")
async def get_user_profile(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить расширенный профиль пользователя"""
    service = UserService(db)
    # Здесь можно добавить логику для получения профиля с прогрессом
    return {"message": f"Profile for user {user_id}"}
