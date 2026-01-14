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
        self.hf_api_token = os.getenv("HF_API_TOKEN")
        self.hf_models: List[str] = [
            "Qwen/Qwen2.5-7B-Instruct",
            "google/gemma-2-9b-it",
        ]
        self.hf_url = "https://router.huggingface.co/v1/chat/completions"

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
        await self.dao.delete_all(self.session)


class ReadingService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ReadingDAO())
        self.reading_result_dao = ReadingResultDAO()

    async def create_exercise(self, exercise: ReadingSchema | list[ReadingSchema]):
        return await super().create_exercise(exercise)

    async def get_result(
        self, content: str, answers: list[ReadingQuestionAnswerSchema], attempt_id: int
    ) -> ReadingResultSchema:

        # Проверяем все ответы с помощью AI
        answer_results = await self.ai_check_reading_answers(content, answers)

        results = []
        for answer, answer_result in zip(answers, answer_results):
            reading_result = {
                "attempt_id": attempt_id,
                "question": answer.question,
                "user_answer": answer.user_answer,
                "is_correct": answer_result.is_correct,
                "ai_feedback": answer_result.ai_feedback,
            }

            await self.reading_result_dao.create(self.session, **reading_result)

            del reading_result["attempt_id"]
            results.append(ReadingAnswerResultSchema.model_validate(reading_result))

        return ReadingResultSchema(attempt_id=attempt_id, answers_result=results)

    async def ai_check_reading_answers(
        self, content: str, answers: list[ReadingQuestionAnswerSchema]
    ) -> list[ReadingAnswerResultSchema]:
        """Проверяет ответы на вопросы по чтению с помощью AI"""
        
        # Если нет токена HF — возвращаем фолбэк
        if not self.hf_api_token:
            return self._fallback_stub_reading(content, answers)

        # Формируем промпт для всех вопросов сразу
        prompt = self._build_reading_prompt(content, answers)

        for model in self.hf_models:
            try:
                response = self._call_hf(prompt, model)
                response.raise_for_status()
                ai_response = self._extract_content(response.json())
                parsed = self._parse_json_block(ai_response)
                
                # Преобразуем ответ AI в список ReadingAnswerResultSchema
                return self._parse_reading_response(answers, parsed)
                
            except Exception as e:
                print(f"Ошибка при вызове модели {model}: {e}")
                continue

        # Если все модели не сработали, используем фолбэк
        return self._fallback_stub_reading(content, answers)

    def _call_hf(self, prompt: str, model: str) -> requests.Response:
        """Вызывает Hugging Face API"""
        headers = {
            "Authorization": f"Bearer {self.hf_api_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,  # Немного творчества для проверки ответов
            "max_tokens": 1000,
        }
        return requests.post(self.hf_url, headers=headers, json=payload, timeout=30)

    def _extract_content(self, response_json: dict) -> str:
        """Извлекает контент из ответа HF API"""
        try:
            return response_json["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return ""

    def _parse_json_block(self, text: str) -> dict:
        """Парсит JSON блок из текста ответа"""
        cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
        start = cleaned.find("{")
        end = cleaned.rfind("}") + 1
        if start == -1 or end <= start:
            raise ValueError("JSON block not found in HF response")
        return json.loads(cleaned[start:end])

    def _build_reading_prompt(self, content: str, answers: list[ReadingQuestionAnswerSchema]) -> str:
        """Строит промпт для проверки ответов на вопросы по чтению"""
        
        questions_text = "\n".join([
            f"Q{i+1}: {answer.question}\nA{i+1}: {answer.user_answer}"
            for i, answer in enumerate(answers)
        ])
        
        return f"""
        You are an English reading comprehension tutor. Your task is to evaluate student's answers to questions about a given text.
        Return ONLY valid JSON, no Markdown, no additional text.

        Text:
        \"\"\"{content}\"\"\"

        Student's Questions and Answers:
        {questions_text}

        Your task:
        1. For each question, determine if the student's answer is correct based on the text.
        2. Consider an answer correct if it:
           - Contains key information from the text
           - Is factually accurate
           - Shows understanding of the main ideas
        3. Provide constructive feedback in Russian.

        Important: Return JSON in this exact format:
        {{
          "answers": [
            {{
              "question": "the original question text",
              "is_correct": true/false,
              "ai_feedback": "Your feedback in Russian here. If correct, explain why. If incorrect, explain what was wrong and suggest improvement."
            }},
            // ... repeat for each answer
          ]
        }}

        Remember:
        - Keep feedback educational and supportive
        - If answer is partially correct, explain what's missing
        - Focus on comprehension, not just word matching
        """

    def _parse_reading_response(self, original_answers: list[ReadingQuestionAnswerSchema], 
                               ai_response: dict) -> list[ReadingAnswerResultSchema]:
        """Парсит ответ AI в список ReadingAnswerResultSchema"""
        
        results = []
        ai_answers = ai_response.get("answers", [])
        
        for i, (original, ai) in enumerate(zip(original_answers, ai_answers)):
            # Проверяем, что AI вернул ответ для этого вопроса
            if i < len(ai_answers) and ai.get("question", "").strip():
                results.append(
                    ReadingAnswerResultSchema(
                        question=original.question,
                        user_answer=original.user_answer,
                        is_correct=ai.get("is_correct", False),
                        ai_feedback=ai.get("ai_feedback", "No feedback provided")
                    )
                )
            else:
                # Если AI не вернул ответ для этого вопроса, используем фолбэк
                results.append(self._simple_check_reading_answer(original, original.user_answer))
        
        return results

    def _simple_check_reading_answer(self, answer: ReadingQuestionAnswerSchema, user_answer: str) -> ReadingAnswerResultSchema:
        """Простая проверка ответа (фолбэк)"""
        # Базовая эвристика для быстрой проверки
        is_correct = len(user_answer.strip()) > 10  # Просто пример
        feedback = "Хороший ответ!" if is_correct else "Попробуйте дать более развернутый ответ."
        
        return ReadingAnswerResultSchema(
            question=answer.question,
            user_answer=user_answer,
            is_correct=is_correct,
            ai_feedback=feedback
        )

    def _fallback_stub_reading(self, content: str, answers: list[ReadingQuestionAnswerSchema]) -> list[ReadingAnswerResultSchema]:
        """Фолбэк-метод при недоступности AI"""
        results = []
        for answer in answers:
            # Старая эвристика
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
                ai_feedback = "Пока нет ответа. Попробуйте сформулировать его полным предложением."
            elif is_correct:
                ai_feedback = "Хороший ответ."
            else:
                ai_feedback = "Ответ не совпадает с текстом. Перечитайте отрывок и уточните детали."

            results.append(
                ReadingAnswerResultSchema(
                    question=answer.question,
                    user_answer=answer.user_answer,
                    is_correct=is_correct,
                    ai_feedback=ai_feedback,
                )
            )
        return results

    # Старый метод оставляем для обратной совместимости, но он теперь не используется в get_result
    def ai_check_reading_answer(
        self, content: str, answer: ReadingQuestionAnswerSchema
    ) -> ReadingAnswerResultSchema:
        """Синхронная версия для обратной совместимости"""
        # Используем простую проверку
        return self._simple_check_reading_answer(answer, answer.user_answer)


class EssayService(ExerciseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, EssayDAO())
        self.essay_result_dao = EssayResultDAO()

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
            return self._fallback_stub(user_essay, error_text="No hf api token detected")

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

    def _fallback_stub(self, user_essay: str, error_text: str = "") -> list[EssayErrorsSchema]:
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
            if error_text:
                errors.append(
                    EssayErrorsSchema(
                        error_fragment="—",
                        error_type="analysis",
                        explanation=error_text,
                        correction=None,
                    )
                )
            else:
                errors.append(
                    EssayErrorsSchema(
                        error_fragment="—",
                        error_type="analysis",
                        explanation="Не удалось получить анализ. Проверьте текст вручную или повторите отправку.",
                        correction=None,
                    )
                )
        return errors
