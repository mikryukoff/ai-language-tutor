import json
import os
import re
from typing import List

import requests
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.exercises.dao import (
    ReadingDAO,
    EssayDAO,
    ReadingResultDAO,
    EssayResultDAO,
)
from app.domains.exercises.schemas import (
    ReadingSchema,
    EssaySchema,
    ReadingResultSchema,
    EssayResultSchema,
    ReadingQuestionAnswerSchema,
    ReadingAnswerResultSchema,
    EssayErrorsSchema,
)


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
        self, content: str, answers: list[ReadingQuestionAnswerSchema], attempt_id: int
    ) -> ReadingResultSchema:

        results = []

        for answer in answers:
            result = self.ai_check_reading_answer(content, answer)

            reading_result = {
                "attempt_id": attempt_id,
                "question": answer.question,
                "user_answer": answer.user_answer,
                "is_correct": result.is_correct,
                "ai_feedback": result.ai_feedback,
            }

            await self.reading_result_dao.create(self.session, **reading_result)

            del reading_result["attempt_id"]

            results.append(ReadingAnswerResultSchema.model_validate(reading_result))

        return ReadingResultSchema(attempt_id=attempt_id, answers_result=results)

    def ai_check_reading_answer(
        self, content: str, answer: ReadingQuestionAnswerSchema
    ) -> ReadingAnswerResultSchema:
        # Простая эвристика: считаем ответ корректным, если есть разумное пересечение
        # содержательных слов с текстом задания.
        user_words = {
            w
            for w in re.findall(r"[A-Za-z']+", answer.user_answer.lower())
            if len(w) > 2
        }
        content_words = {
            w for w in re.findall(r"[A-Za-z']+", content.lower()) if len(w) > 2
        }

        overlap = 0.0
        if user_words:
            overlap = len(user_words & content_words) / len(user_words)

        is_correct = overlap >= 0.3 and len(user_words) >= 2

        if not user_words:
            ai_feedback = (
                "Пока нет ответа. Попробуйте сформулировать его полным предложением."
            )
        elif is_correct:
            ai_feedback = "Хороший ответ."
        else:
            ai_feedback = (
                "Ответ не совпадает с текстом. Перечитайте отрывок и уточните детали."
            )

        return ReadingAnswerResultSchema(
            question=answer.question,
            user_answer=answer.user_answer,
            is_correct=is_correct,
            ai_feedback=ai_feedback,
        )


class EssayService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, EssayDAO())
        self.essay_result_dao = EssayResultDAO()
        self.hf_api_token = os.getenv("HF_API_TOKEN")
        self.hf_models: List[str] = [
            "Qwen/Qwen2.5-7B-Instruct",
            "google/gemma-2-9b-it",
        ]
        self.hf_url = "https://router.huggingface.co/v1/chat/completions"

    async def create_exercise(self, exercise: EssaySchema | list[EssaySchema]):
        return await super().create_exercise(exercise)

    async def get_result(
        self, essay: EssaySchema, user_essay: str, attempt_id: int
    ) -> EssayResultSchema:

        word_count = len(re.findall(r"\b\w+\b", user_essay))
        errors = await self.ai_check_essay(essay, user_essay)

        for error in errors:
            await self.essay_result_dao.create(
                self.session,
                attempt_id=attempt_id,
                user_essay=user_essay,
                error_fragment=error.error_fragment,
                error_type=error.error_type,
                explanation=error.explanation,
                correction=error.correction,
            )

        return EssayResultSchema(
            attempt_id=attempt_id,
            user_essay=user_essay,
            essay_result=errors,
            essay_theme=essay.essay_theme,
            essay_rules=essay.essay_rules,
            word_count=word_count,
            target_words=100,
        )

    async def ai_check_essay(
        self, essay: EssaySchema, user_essay: str
    ) -> list[EssayErrorsSchema]:
        # Если нет токена HF — возвращаем минимальный фоллбек
        if not self.hf_api_token:
            return self._fallback_stub(user_essay)

        prompt = self._build_hf_prompt(essay, user_essay)

        for model in self.hf_models:
            try:
                response = self._call_hf(prompt, model)
                response.raise_for_status()
                content = self._extract_content(response.json())
                parsed = self._parse_json_block(content)

                parsed_errors = [
                    EssayErrorsSchema(
                        error_fragment=item.get("error_fragment", ""),
                        error_type=item.get("error_type", "grammar"),
                        explanation=item.get("explanation", ""),
                        correction=item.get("correction"),
                    )
                    for item in parsed.get("errors", [])
                ]

                return parsed_errors
            except Exception:
                continue

        return self._fallback_stub(user_essay)

    def _call_hf(self, prompt: str, model: str) -> requests.Response:
        headers = {
            "Authorization": f"Bearer {self.hf_api_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "max_tokens": 500,
        }
        return requests.post(self.hf_url, headers=headers, json=payload, timeout=30)

    def _extract_content(self, response_json: dict) -> str:
        try:
            return response_json["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return ""

    def _parse_json_block(self, text: str) -> dict:
        cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
        start = cleaned.find("{")
        end = cleaned.rfind("}") + 1
        if start == -1 or end <= start:
            raise ValueError("JSON block not found in HF response")
        return json.loads(cleaned[start:end])

    def _build_hf_prompt(self, essay: EssaySchema, user_essay: str) -> str:
        return f"""
        You are an English writing tutor. Check the student's essay for grammar, style, and structure.
        Focus on articles, verb tenses, subject-verb agreement, punctuation, and sentence structure.
        Return ONLY JSON, no Markdown.

        Context:
        - Theme: {essay.essay_theme}
        - Rules: {essay.essay_rules}

        Essay:
        \"\"\"{user_essay}\"\"\"

        JSON format:
        {{
        "errors": [
            {{
            "error_fragment": "original text fragment",
            "error_type": "grammar|style|punctuation|structure",
            "explanation": "what is wrong(explained in Russian)",
            "correction": "suggested fix"
            }}
        ]
        }}
        """

    def _fallback_stub(self, user_essay: str) -> list[EssayErrorsSchema]:
        errors: list[EssayErrorsSchema] = []
        if len(user_essay.split()) < 50:
            errors.append(
                EssayErrorsSchema(
                    error_fragment="Essay length",
                    error_type="structural",
                    explanation="Essay is too short. Aim for at least 100 words",
                    correction=None,
                )
            )
        if "didn't went" in user_essay.lower():
            errors.append(
                EssayErrorsSchema(
                    error_fragment="didn't went",
                    error_type="grammar",
                    explanation="After 'didn't' use the base form of the verb",
                    correction="didn't go",
                )
            )
        if not errors:
            errors.append(
                EssayErrorsSchema(
                    error_fragment="—",
                    error_type="analysis",
                    explanation="Не удалось получить анализ. Проверьте текст вручную или повторите отправку.",
                    correction=None,
                )
            )
        return errors
