from pydantic import BaseModel
from datetime import datetime


class ReadingSchema(BaseModel):
    content: str
    questions: dict[str, str]

    model_config = {'from_attributes': True}


class EssaySchema(BaseModel):
    essay_theme: str
    essay_rules: str

    model_config = {'from_attributes': True}


class ReadingResultSchema(BaseModel):
    attempt_id: int
    question_number: int
    user_answer: str
    is_correct: bool
    ai_feedback: str

    model_config = {'from_attributes': True}


class EssayResultSchema(BaseModel):
    attempt_id: int
    user_essay: str
    error_fragment: str
    error_type: str
    explanation: str
    correction: str | None = None

    model_config = {'from_attributes': True}