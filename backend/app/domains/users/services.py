from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.users.dao import UserDAO
from app.domains.users.schemas import UserSchema, UserCreate, UserInDB

from app.core.exceptions.users import UserAlreadyExistsException, UserNotFoundException


class UserService:
    """Сервис для бизнес-логики пользователей"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_dao = UserDAO()

    async def create_user(self, user_data: UserCreate) -> UserSchema:
        """Создать пользователя с бизнес-правилами"""
        existing = await self.user_dao.find_one_or_none(
            self.session, 
            login=user_data.login
        )
        if existing:
            raise UserAlreadyExistsException(login=user_data.login)

        # Хешируем пароль
        user_dict = user_data.model_dump()
        user_dict['hashed_password'] = self._hash_password(user_dict.pop('password'))
        
        # Создаем пользователя
        user = await self.user_dao.create(self.session, **user_dict)
        return UserInDB.model_validate(user)

    async def get_user_info(self, id: int) -> dict[str, Any]:
        """Получить информацию о пользователе"""
        user = await self.user_dao.get(self.session, id)
        if not user:
            raise UserNotFoundException(user_id=id)
        
        return UserInDB.model_validate(user)

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> list[dict[str, Any]] | dict[str, Any]:
        """Получить всех пользователей"""
        users = await self.user_dao.get_all(self.session, skip=skip, limit=limit)
        if not users:
            raise UserNotFoundException()

        return [UserInDB.model_validate(user) for user in users]

    async def get_users_login_id_list(self) -> list[dict[str, Any]]:
        """Получить список логинов и ID"""
        records = await self.user_dao.get_users_login_id(self.session)
        return [{"id": id, "login": login} for id, login in records]

    def _hash_password(self, password: str) -> str:
        """Хеширование пароля"""
        return f"hashed_{password}"