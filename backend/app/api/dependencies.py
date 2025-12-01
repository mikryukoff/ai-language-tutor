from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import verify_token
from app.domains.users.dao import UserDAO
from app.core.exceptions.auth import InvalidCredentialsException
from app.core.exceptions.users import UserNotFoundException


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/authorization")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
):
    """Получить текущего пользователя из токена"""
    payload = verify_token(token)
    user_id = int(payload.get("sub"))  # Это число (ID пользователя)
    
    if user_id is None:
        raise InvalidCredentialsException(
            detail="Could not validate credentials from jwt token"
        )
    
    # Используем DAO вместо Service
    user_dao = UserDAO()  # ✅ Правильно
    user = await user_dao.get(db, user_id)  # ✅ Ищем по ID
    
    if user is None:
        raise UserNotFoundException(user_id=user_id)
    return user