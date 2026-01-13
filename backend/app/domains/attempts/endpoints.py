from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domains.attempts.services import AttemptService
from app.domains.attempts.schemas import AttemptSchema, AttemptWithExercisesSchema, AttemptWithExercisesResultSchema
from app.domains.users.schemas import UserSchema
from app.api.dependencies import get_current_user
import app.core.exceptions as exc_models


router = APIRouter(
    prefix="/attempts",
    tags=["attempts"],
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
            "description": "Attempt not found"
        },
        status.HTTP_409_CONFLICT: {
            "model": exc_models.ConflictErrorModel,
            "description": "Resource conflict"
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": exc_models.ValidationErrorResponseModel,
            "description": "Validation error in attempt data"
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": exc_models.BaseErrorResponseModel,
            "description": "Internal server error"
        }
    }
)


@router.post(
    "/start",
    response_model=AttemptWithExercisesSchema,
    status_code=status.HTTP_200_OK,
    summary="Start new attempt",
    description="Start a new attempt with random reading and essay exercises"
)
async def start_attempt(
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Создать новую попытку и вернуть упражнения"""
    service = AttemptService(db)
    attempt = await service.create_attempt(current_user.id)
    return attempt


@router.get(
    "/end",
    response_model=AttemptSchema,
    status_code=status.HTTP_200_OK,
    summary="End attempt",
    description="End an attempt with reading and essay exercises"
)
async def end_attempt(
    attempt_num: int,
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Закрыть попытку"""
    service = AttemptService(db)
    attempt = await service.end_attempt(current_user.id, attempt_num)
    return attempt


@router.get(
    "/{attempt_num}",
    response_model=AttemptWithExercisesSchema,
    status_code=status.HTTP_200_OK,
    summary="Get attempt details",
    description="Get attempt details with exercises"
)
async def get_attempt(
    attempt_num: int,
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Получить попытку с упражнениями"""
    service = AttemptService(db)
    attempt = await service.get_attempt_with_exercises(user_id=current_user.id, attempt_num=attempt_num)
    return attempt


@router.post(
    "/{attempt_num}/results",
    response_model=AttemptWithExercisesResultSchema,
    status_code=status.HTTP_200_OK,
    summary="Get attempt with exercises result",
    description="Get attempt details with exercises result"
)
async def get_attempt_with_exercises_result(
    attempt_num: int,
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Получить попытку с результатами"""
    service = AttemptService(db)
    attempt = await service.get_attempt_with_exercises_results(user_id=current_user.id, attempt_num=attempt_num)
    return attempt