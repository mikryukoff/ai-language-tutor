from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domains.attempts.services import AttemptService
from app.domains.attempts.schemas import AttemptSchema, AttemptWithExercisesSchema
from app.domains.users.schemas import UserSchema
from app.api.dependencies import get_current_user


router = APIRouter(prefix="/attempts" , tags=["attempts"])


@router.post(
    "/start",
    response_model=AttemptWithExercisesSchema,
    summary="Start new attempt",
    description="Start a new attempt with random reading and essay exercises"
)
async def start_attempt(
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Начать новую попытку с рандомными упражнениями"""
    service = AttemptService(db)
    attempt = await service.create_attempt(current_user.id)
    
    return attempt


@router.get(
    "/{attempt_num}",
    response_model=AttemptSchema,
    summary="Get attempt details",
    description="Get attempt details with exercises"
)
async def get_attempt(
    attempt_num: int,
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Получить детали попытки"""
    service = AttemptService(db)
    attempt = await service.get_attempt(user_id=current_user.id, attempt_num=attempt_num)
    return attempt