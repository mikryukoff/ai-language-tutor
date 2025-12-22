from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.users.dao import UserDAO
from app.domains.users.schemas import UserCreate, UserInDB, AuthResponse, UserSchema

from app.core.exceptions.users import UserAlreadyExistsException, UserNotFoundException
from app.core.exceptions.auth import InvalidCredentialsException

from app.core.security import verify_password, get_password_hash, create_access_token


class UserService:
    """Сервис для бизнес-логики пользователей"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_dao = UserDAO()

    async def create_user(self, user_data: UserCreate) -> AuthResponse:
        """Создать пользователя с бизнес-правилами"""
        existing = await self.user_dao.find_one_or_none(
            self.session, 
            login=user_data.login
        )
        if existing:
            raise UserAlreadyExistsException(login=user_data.login)

        user_dict = user_data.model_dump()
        user_dict['hashed_password'] = get_password_hash(user_dict.pop('password'))
        
        user = await self.user_dao.create(self.session, **user_dict)
        user_schema = UserInDB.model_validate(user)

        # Создаем токен для нового пользователя
        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=timedelta(minutes=60 * 24 * 7)  # 7 дней
        )
        
        return AuthResponse(
            user=user_schema,
            access_token=access_token,
            token_type="bearer"
        )

    async def authenticate_user(self, login: str, password: str) -> AuthResponse:
        """Аутентифицировать пользователя и вернуть токен"""
        user = await self.user_dao.find_one_or_none(self.session, login=login)
        
        if not user:
            raise InvalidCredentialsException(detail="Invalid login")

        if not verify_password(password, user.hashed_password):
            raise InvalidCredentialsException(detail="Invalid password")
            
        user_schema = UserInDB.model_validate(user)
        
        # Создаем токен
        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=timedelta(minutes=60 * 24 * 7)  # 7 дней
        )
        
        return AuthResponse(
            user=user_schema,
            access_token=access_token,
            token_type="bearer"
        )

    async def get_user_info(self, id: int) -> UserInDB:
        """Получить информацию о пользователе"""
        user = await self.user_dao.get(self.session, id)
        if not user:
            raise UserNotFoundException(user_id=id)
        
        return UserInDB.model_validate(user)

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> list[UserInDB]:
        """Получить всех пользователей"""
        users = await self.user_dao.get_all(self.session, skip=skip, limit=limit)
        return [UserInDB.model_validate(user) for user in users]

    async def delete_user(self, id: int) -> UserSchema:
        """Удалить пользователя"""
        user = await self.user_dao.delete(self.session, id=id)
        if not user:
            raise UserNotFoundException(user_id=id)
        return UserSchema.model_validate(user)

    async def delete_all_users(self) -> dict[str, int]:
        """Удалить пользователя"""
        users_count = await self.user_dao.delete_all(self.session)
        return {"deleted_users_count": users_count}