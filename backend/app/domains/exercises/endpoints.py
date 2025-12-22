from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domains.attempts.services import AttemptService
from app.domains.exercises.services import ReadingService, EssayService
from app.domains.exercises.schemas import (ReadingSchema,
                                           EssaySchema,
                                           ReadingQuestionAnswerSchema,
                                           EssayResultSchema,
                                           ReadingResultSchema)
from app.domains.users.schemas import UserSchema
from app.api.dependencies import get_current_user
import app.core.exceptions.schemas as exc_models


router = APIRouter(
    prefix="/exercises",
    tags=["exercises"], 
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
            "description": "Exercise not found"
        },
        status.HTTP_409_CONFLICT: {
            "model": exc_models.ConflictErrorModel,
            "description": "Resource conflict"
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": exc_models.ValidationErrorResponseModel,
            "description": "Validation error in exercise data"
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": exc_models.BaseErrorResponseModel,
            "description": "Internal server error"
        }
    }
)


@router.post(
    "/reading/single",
    response_model=ReadingSchema,
    summary="Create single reading exercise",
    description="Create a single reading exercise"
)
async def create_single_reading_exercise(
    exercise: ReadingSchema,
    db: AsyncSession = Depends(get_db)
):
    """Создать одно упражнение для чтения"""
    service = ReadingService(db)
    return await service.create_exercise(exercise)


@router.post(
    "/reading/batch",
    response_model=list[ReadingSchema],
    summary="Create multiple reading exercises",
    description="Create multiple reading exercises at once"
)
async def create_batch_reading_exercises(
    exercises: list[ReadingSchema],
    db: AsyncSession = Depends(get_db)
):
    """Создать несколько упражнений для чтения"""
    service = ReadingService(db)
    return await service.create_exercise(exercises)


@router.post(
    "/essay/single",
    response_model=EssaySchema,
    summary="Create single essay exercise",
    description="Create a single essay exercise"
)
async def create_single_essay_exercise(
    exercise: EssaySchema,
    db: AsyncSession = Depends(get_db)
):
    """Создать одно упражнение для чтения"""
    service = EssayService(db)
    return await service.create_exercise(exercise)


@router.post(
    "/essay/batch",
    response_model=list[EssaySchema],
    summary="Create multiple essay exercises",
    description="Create multiple essay exercises at once"
)
async def create_batch_essay_exercises(
    exercises: list[EssaySchema],
    db: AsyncSession = Depends(get_db)
):
    """Создать несколько упражнений для чтения"""
    service = EssayService(db)
    return await service.create_exercise(exercises)


@router.post(
    "/reading/result",
    response_model=ReadingResultSchema,
    status_code=status.HTTP_200_OK,
    summary="Check reading answers",
    description="Check answers for reading comprehension exercise"
)
async def check_reading_result(
    answers: list[ReadingQuestionAnswerSchema],
    attempt_num: int,
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Проверить ответы на упражнение по чтению"""
    attempt_service = AttemptService(db)
    attempt_data = await attempt_service.get_attempt_with_exercises(
        user_id=current_user.id,
        attempt_num=attempt_num
    )
    attempt = await attempt_service.attempt_dao.find_one_or_none(
        db, user_id=current_user.id, attempt_num=attempt_num
    )

    service = ReadingService(db)
    return await service.get_result(
        content=attempt_data.reading_exercise.content,
        answers=answers,
        attempt_id=attempt.id
    )


@router.post(
    "/essay/result",
    response_model=EssayResultSchema,
    status_code=status.HTTP_200_OK,
    summary="Check essay",
    description="Check essay for errors and get feedback"
)
async def check_essay_result(
    user_essay: str,
    attempt_num: int,
    current_user: UserSchema = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Проверить эссе"""
    attempt_service = AttemptService(db)
    attempt_data = await attempt_service.get_attempt_with_exercises(
        user_id=current_user.id,
        attempt_num=attempt_num
    )
    attempt = await attempt_service.attempt_dao.find_one_or_none(
        db, user_id=current_user.id, attempt_num=attempt_num
    )

    service = EssayService(db)
    return await service.get_result(
        essay=attempt_data.essay_exercise,
        user_essay=user_essay,
        attempt_id=attempt.id
    )


@router.delete("/reading")
async def delete_all_reading_exercises(db: AsyncSession = Depends(get_db)):
    """Удалить все упражнения на чтение"""
    service = ReadingService(db)
    return await service.delete_all()

@router.delete("/essay")
async def delete_all_essay_exercises(db: AsyncSession = Depends(get_db)):
    """Удалить все упражнения на чтение"""
    service = EssayService(db)
    return await service.delete_all()