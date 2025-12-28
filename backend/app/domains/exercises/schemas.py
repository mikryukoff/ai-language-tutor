from pydantic import BaseModel


class ReadingSchema(BaseModel):
    content: str
    questions: dict[str, str]

    model_config = {'from_attributes': True}


class EssaySchema(BaseModel):
    essay_theme: str
    essay_rules: str

    model_config = {'from_attributes': True}


class ReadingQuestionAnswerSchema(BaseModel):
    question: str
    user_answer: str

    model_config = {'from_attributes': True}


class ReadingAnswerResultSchema(ReadingQuestionAnswerSchema):
    is_correct: bool
    ai_feedback: str


class ReadingResultSchema(BaseModel):
    attempt_id: int
    answers_result: list[ReadingAnswerResultSchema]

    model_config = {'from_attributes': True}


class EssayErrorsSchema(BaseModel):
    error_fragment: str
    error_type: str
    explanation: str
    correction: str | None = None

    model_config = {'from_attributes': True}


class EssayResultSchema(EssaySchema):
    attempt_id: int
    user_essay: str
    essay_result: list[EssayErrorsSchema]
    word_count: int | None = None
    target_words: int | None = None
