from app.core.base_dao import BaseDAO
from app.domains.attempts.models import Attempt


class AttemptDAO(BaseDAO[Attempt]):
    """DAO для работы с попытками со специфичными методами"""

    def __init__(self):
        super().__init__(Attempt)
