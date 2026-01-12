from app.domains.attempts.dao import AttemptDAO
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.domains.attempts.schemas import AttemptSchema, AttemptWithExercisesSchema
from app.domains.attempts.models import Attempt
from app.domains.exercises.dao import ReadingDAO, EssayDAO
from app.core.exceptions.exercises import ExerciseNotFoundException
from app.core.exceptions.attempts import AttemptNotFoundException
from app.core.load_exercises import load_exercises

from datetime import datetime


class AttemptService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.attempt_dao = AttemptDAO()
        self.reading_exercise_dao = ReadingDAO()
        self.essay_exercise_dao = EssayDAO()

    async def create_attempt(self, user_id: int) -> AttemptWithExercisesSchema:
        """Создать попытку с рандомными упражнениями обоих типов"""
        reading_exercise = await self.reading_exercise_dao.find_one_or_none(self.session)
        essay_exercise = await self.essay_exercise_dao.find_one_or_none(self.session)

        if not reading_exercise and not essay_exercise:
            await load_exercises(self.session)

        reading_exercise = await self.reading_exercise_dao.get_random(self.session)
        essay_exercise = await self.essay_exercise_dao.get_random(self.session)
        
        if not reading_exercise:
            raise ExerciseNotFoundException("No reading exercises available")
        if not essay_exercise:
            raise ExerciseNotFoundException("No essay exercises available")
        
        attempt_num = await self._get_next_attempt_num(user_id)
        
        # Создаем попытку
        attempt_data = {
            "attempt_num": attempt_num,
            "user_id": user_id,
            "reading_exercise_id": reading_exercise.id,
            "essay_exercise_id": essay_exercise.id
        }
        
        await self.attempt_dao.create(self.session, **attempt_data)

        attempt_data["reading_exercise"] = reading_exercise
        attempt_data["essay_exercise"] = essay_exercise
        
        return AttemptWithExercisesSchema.model_validate(attempt_data)

    async def get_attempt(self, user_id: int, attempt_num: int) -> AttemptSchema:
        attempt = await self.attempt_dao.find_one_or_none(self.session, user_id=user_id, attempt_num=attempt_num)

        if not attempt:
            raise AttemptNotFoundException(attempt_num, user_id)

        return AttemptSchema.model_validate(attempt)

    async def get_attempt_with_exercises(self, user_id: int, attempt_num: int) -> AttemptWithExercisesSchema:
        attempt = await self.attempt_dao.find_one_or_none(self.session, user_id=user_id, attempt_num=attempt_num)

        if not attempt:
            raise AttemptNotFoundException(attempt_num, user_id)

        reading_exercise = await self.reading_exercise_dao.get(self.session, id=attempt.reading_exercise_id)
        essay_exercise = await self.essay_exercise_dao.get(self.session, id=attempt.essay_exercise_id)

        if not reading_exercise:
            raise ExerciseNotFoundException("No reading exercises available")
        if not essay_exercise:
            raise ExerciseNotFoundException("No essay exercises available")

        attempt = attempt.to_dict()
        attempt["reading_exercise"] = reading_exercise
        attempt["essay_exercise"] = essay_exercise
        
        return AttemptWithExercisesSchema.model_validate(attempt)

    async def end_attempt(self, user_id: int, attempt_num: int) -> AttemptSchema:
        attempt = await self.attempt_dao.find_one_or_none(self.session, user_id=user_id, attempt_num=attempt_num)

        if not attempt:
            raise AttemptNotFoundException(attempt_num, user_id)

        updated_attempt = await self.attempt_dao.update(
            self.session,
            instance=attempt,
            completed_at=datetime.utcnow()
        )
        return AttemptSchema.model_validate(updated_attempt)

    async def _get_next_attempt_num(self, user_id: int) -> int:
        """Получить следующий номер попытки для пользователя"""
        stmt = select(func.max(Attempt.attempt_num)).where(Attempt.user_id == user_id)
        result = await self.session.execute(stmt)
        max_attempt_num = result.scalar()
        return 1 if max_attempt_num is None else max_attempt_num + 1