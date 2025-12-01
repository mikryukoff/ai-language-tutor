from app.domains.exercises.dao import ReadingDAO, EssayDAO
from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.exercises.schemas import ReadingSchema, EssaySchema


class ExerciseService:
    def __init__(self, session: AsyncSession, dao) -> None:
        self.session = session
        self.dao = dao

    async def create_exercise(self, exercise):
        exercise_data = exercise.model_dump()
        exercise_data = await self.dao.create(self.session, **exercise_data)
        return exercise.model_validate(exercise_data)

    async def get_exercise(self):
        return await self.dao.get_random(self.session)


class ReadingService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ReadingDAO())

    async def create_exercise(self, exercise: ReadingSchema):
        return await super().create_exercise(exercise)

    async def get_exercise(self):
        exercise = await super().get_exercise()
        return ReadingSchema.model_validate(exercise)


class EssayService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, EssayDAO())

    async def create_exercise(self, exercise: EssaySchema):
        return await super().create_exercise(exercise)

    async def get_exercise(self):
        exercise = await super().get_exercise()
        return EssaySchema.model_validate(exercise)