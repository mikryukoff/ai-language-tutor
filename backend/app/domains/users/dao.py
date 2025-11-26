from app.core.base_dao import BaseDAO
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Row
from app.domains.users.models import User
from typing import Sequence


class UserDAO(BaseDAO[User]):
    """DAO для работы с пользователями со специфичными методами"""
    
    def __init__(self):
        super().__init__(User)

    async def get_users_login_id(self, session: AsyncSession) -> Sequence[Row[tuple[int, str]]]:
        """Получить список (id, login) всех пользователей"""
        query = select(User.id, User.login)
        result = await session.execute(query)
        return result.all()