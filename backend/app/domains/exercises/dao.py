from app.core.base_dao import BaseDAO
from app.domains.exercises.models import ReadingResult, EssayResult, ReadingExercise, EssayExercise


class ReadingDAO(BaseDAO[ReadingExercise]):
    """DAO для работы с упражнениями со специфичными методами"""

    def __init__(self):
        super().__init__(ReadingExercise)


class EssayDAO(BaseDAO[EssayExercise]):
    """DAO для работы с упражнениями со специфичными методами"""

    def __init__(self):
        super().__init__(EssayExercise)


class ReadingResultDAO(BaseDAO[ReadingResult]):
    """DAO для работы с результатом первого упражнения со специфичными методами"""

    def __init__(self):
        super().__init__(ReadingResult)


class EssayResultDAO(BaseDAO[EssayResult]):
    """DAO для работы с результатом второго упражнения со специфичными методами"""

    def __init__(self):
        super().__init__(EssayResult)