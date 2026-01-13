from app.domains.attempts.dao import AttemptDAO
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.domains.attempts.schemas import AttemptSchema, AttemptWithExercisesSchema, AttemptWithExercisesResultSchema
from app.domains.attempts.models import Attempt
from app.domains.exercises.schemas import ReadingResultSchema, EssayResultSchema, ReadingAnswerResultSchema, EssayErrorsSchema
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
        try:
            reading_exercise = await self.reading_exercise_dao.find_one_or_none(self.session)
            essay_exercise = await self.essay_exercise_dao.find_one_or_none(self.session)
            if not reading_exercise and not essay_exercise:
                await load_exercises(self.session)
        except Exception as e:
            pass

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

    async def get_attempt_with_exercises_results(self, user_id: int, attempt_num: int) -> AttemptWithExercisesResultSchema:
        stmt = (
            select(Attempt)
            .options(
                selectinload(Attempt.reading_results),
                selectinload(Attempt.essay_results),
                selectinload(Attempt.reading_exercise),
                selectinload(Attempt.essay_exercise)
            )
            .where(Attempt.user_id == user_id, Attempt.attempt_num == attempt_num)
        )
        
        result = await self.session.execute(stmt)
        attempt = result.scalar_one_or_none()
        
        if not attempt:
            raise AttemptNotFoundException(attempt_num, user_id)
        
        # Адаптируем данные для ReadingResultSchema
        reading_results_list = []
        if attempt.reading_results:
            # Группируем результаты по attempt_id (у вас может быть один ReadingResult на attempt)
            # или создаем отдельный ReadingResultSchema для каждого вопроса
            reading_result = ReadingResultSchema(
                attempt_id=attempt.id,
                answers_result=[
                    ReadingAnswerResultSchema(
                        question=r.question,
                        user_answer=r.user_answer,
                        is_correct=r.is_correct,
                        ai_feedback=r.ai_feedback
                    )
                    for r in attempt.reading_results
                ]
            )
            reading_results_list.append(reading_result)
        
        # Адаптируем данные для EssayResultSchema
        essay_results_list = []
        if attempt.essay_results and attempt.essay_exercise:
            # Получаем текст эссе из первого результата (предполагаем, что он один)
            user_essay = attempt.essay_results[0].user_essay if attempt.essay_results else ""
            
            essay_result = EssayResultSchema(
                attempt_id=attempt.id,
                essay_theme=attempt.essay_exercise.essay_theme,
                essay_rules=attempt.essay_exercise.essay_rules,
                user_essay=user_essay,
                essay_result=[
                    EssayErrorsSchema(
                        error_fragment=e.error_fragment,
                        error_type=e.error_type,
                        explanation=e.explanation,
                        correction=e.correction
                    )
                    for e in attempt.essay_results
                ],
                word_count=None,  # Рассчитайте если нужно
                target_words=None  # Установите если есть
            )
            essay_results_list.append(essay_result)
        
        # Создаем словарь для валидации
        attempt_data = {
            "id": attempt.id,
            "attempt_num": attempt.attempt_num,
            "user_id": attempt.user_id,
            "reading_exercise_id": attempt.reading_exercise_id,
            "essay_exercise_id": attempt.essay_exercise_id,
            "completed_at": attempt.completed_at,
            "reading_results": reading_results_list,
            "essay_results": essay_results_list
        }
        
        return AttemptWithExercisesResultSchema.model_validate(attempt_data)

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