from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.domains.exercises.schemas import ReadingSchema, EssaySchema, EssayResultSchema, ReadingResultSchema


class AttemptSchema(BaseModel):
    attempt_num: int
    user_id: int
    reading_exercise_id: int
    essay_exercise_id: int
    completed_at: Optional[datetime] = None

    model_config = {'from_attributes': True}


class AttemptWithExercisesSchema(AttemptSchema):
    reading_exercise: ReadingSchema
    essay_exercise: EssaySchema


class AttemptWithExercisesResultSchema(AttemptSchema):
    reading_results: list[ReadingResultSchema]
    essay_results: list[EssayResultSchema]