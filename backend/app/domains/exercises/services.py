from app.domains.exercises.dao import ReadingDAO, EssayDAO, ReadingResultDAO, EssayResultDAO
from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.exercises.schemas import (ReadingSchema,
                                           EssaySchema,
                                           ReadingResultSchema,
                                           EssayResultSchema,
                                           ReadingQuestionAnswerSchema,
                                           ReadingAnswerResultSchema,
                                           EssayErrorsSchema)


class ExerciseService:
    def __init__(self, session: AsyncSession, dao) -> None:
        self.session = session
        self.dao = dao

    async def create_exercise(self, exercise):
        if isinstance(exercise, list):
            exercise_data = [i.model_dump() for i in exercise]
            exercise_data = await self.dao.create_many(self.session, exercise_data)
            exercise_model = exercise[0]
            return [exercise_model.model_validate(i) for i in exercise_data]
        else:
            exercise_data = exercise.model_dump()
            exercise_data = await self.dao.create(self.session, **exercise_data)
            return exercise.model_validate(exercise_data)

    async def delete_all(self):
        self.dao.delete_all(self.session)


class ReadingService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ReadingDAO())
        self.reading_result_dao = ReadingResultDAO()

    async def create_exercise(self, exercise: ReadingSchema | list[ReadingSchema]):
        return await super().create_exercise(exercise)

    async def get_result(
        self,
        content: str,
        answers: list[ReadingQuestionAnswerSchema],
        attempt_id: int
    ) -> ReadingResultSchema:

        results = []
        
        for answer in answers:
            result = self.ai_check_reading_answer(content, answer)

            reading_result = {
                "attempt_id": attempt_id,
                "question": answer.question,
                "user_answer": answer.user_answer,
                "is_correct": result.is_correct,
                "ai_feedback": result.ai_feedback
            }
            
            await self.reading_result_dao.create(self.session, **reading_result)

            del reading_result["attempt_id"]
            
            results.append(ReadingAnswerResultSchema.model_validate(reading_result))
        
        return ReadingResultSchema(attempt_id=attempt_id, answers_result=results)

    def ai_check_reading_answer(
        self,
        content: str,
        answer: ReadingQuestionAnswerSchema
    ) -> ReadingAnswerResultSchema:
        # Заглушка для ИИ проверки
        # В реальности здесь будет обращение к ML модели
        
        # Простая логика для примера
        is_correct = False
        ai_feedback = "Consider reviewing the text"
        
        if answer.user_answer and len(answer.user_answer.strip()) > 3:
            is_correct = True
            ai_feedback = "Good answer!"
        
        return ReadingAnswerResultSchema(
            question=answer.question,
            user_answer=answer.user_answer,
            is_correct=is_correct,
            ai_feedback=ai_feedback
        )


class EssayService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, EssayDAO())
        self.essay_result_dao = EssayResultDAO()

    async def create_exercise(self, exercise: EssaySchema | list[EssaySchema]):
        return await super().create_exercise(exercise)

    async def get_result(
        self,
        essay: EssaySchema,
        user_essay: str,
        attempt_id: int
    ) -> EssayResultSchema:

        # Проверяем эссе ИИ
        errors = self.ai_check_essay(essay, user_essay)
        
        # Сохраняем каждый результат ошибки в БД
        for error in errors:
            await self.essay_result_dao.create(
                self.session,
                attempt_id=attempt_id,
                user_essay=user_essay,
                error_fragment=error.error_fragment,
                error_type=error.error_type,
                explanation=error.explanation,
                correction=error.correction
            )
        
        return EssayResultSchema(
            attempt_id=attempt_id,
            user_essay=user_essay,
            essay_result=errors,
            essay_theme=essay.essay_theme,
            essay_rules=essay.essay_rules
        )

    def ai_check_essay(
        self,
        essay: EssaySchema,
        user_essay: str
    ) -> list[EssayErrorsSchema]:
        # Заглушка для ИИ проверки эссе
        # В реальности здесь будет обращение к ML модели
        
        errors = []
        
        if "didn't went" in user_essay.lower():
            errors.append(EssayErrorsSchema(
                error_fragment="didn't went",
                error_type="grammatical",
                explanation="After 'didn't' use the base form of the verb",
                correction="didn't go"
            ))
        
        if len(user_essay.split()) < 50:  # Пример проверки длины
            errors.append(EssayErrorsSchema(
                error_fragment="Essay length",
                error_type="structural",
                explanation="Essay is too short. Aim for at least 100 words",
                correction=None
            ))
        
        return errors