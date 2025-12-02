from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domains.attempts.services import AttemptService
from app.domains.exercises.services import ReadingService, EssayService
from app.domains.exercises.schemas import (ReadingSchema,
                                           EssaySchema,
                                           ReadingAnswerResultSchema,
                                           ReadingQuestionAnswerSchema,
                                           EssayResultSchema,
                                           ReadingResultSchema)
from app.domains.users.schemas import UserSchema
from app.api.dependencies import get_current_user
from typing import Union


router = APIRouter(prefix="/exercises" , tags=["exercises"])


def get_service(
    db: AsyncSession,
    exercise: Union[ReadingSchema, EssaySchema] | None = None,
    type: str | None = None
):
    if isinstance(exercise, ReadingSchema) or type == "reading":
        return ReadingService(db)
    elif isinstance(exercise, EssaySchema) or type == "essay":
        return EssayService(db)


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