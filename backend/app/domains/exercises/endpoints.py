from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domains.exercises.services import ReadingService, EssayService
from app.domains.exercises.schemas import ReadingSchema, EssaySchema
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
    "/reading",
    response_model=ReadingSchema
)
async def create_reading_exercise(
    exercise: ReadingSchema,
    db: AsyncSession = Depends(get_db)
):
    service = ReadingService(db)
    return await service.create_exercise(exercise)


@router.post(
    "/essay",
    response_model=EssaySchema
)
async def create_essay_exercise(
    exercise: EssaySchema,
    db: AsyncSession = Depends(get_db)
):
    service = EssayService(db)
    return await service.create_exercise(exercise)


@router.get(
    "/{type}",
    response_model=Union[ReadingSchema, EssaySchema]
)
async def get_exercise(type: str, db: AsyncSession = Depends(get_db)):
    service = get_service(db, type=type)
    return await service.get_exercise()