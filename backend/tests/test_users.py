import pytest
from app.domains.users.models import User
from app.domains.users.services import UserService
from app.domains.users.schemas import UserCreate

from app.core.exceptions import UserAlreadyExistsException, UserNotFoundException


@pytest.mark.asyncio
async def test_get_users(db_session):
    user = User(login="testusers", hashed_password="hashedTd1password", grade=1)
    db_session.add(user)
    await db_session.commit()
    
    service = UserService(db_session)
    users = await service.get_all_users()
    
    assert len(users) == 1
    assert users[0].login == "testusers"


@pytest.mark.asyncio
async def test_create_user(db_session):
    user_data = UserCreate(
        login="newuser", 
        password="plaIn0password", 
        grade=1
    )
    service = UserService(db_session)
    
    created_user = await service.create_user(user_data)
    
    assert created_user.model_dump()["user"]["login"] == "newuser"
    
    users = await service.get_all_users()
    assert len(users) == 1
    assert users[0].login == "newuser"


@pytest.mark.asyncio
async def test_create_user_duplicate_login(db_session):
    user1 = User(login="duplicate", hashed_password="hasHed_pass1", grade=1)
    db_session.add(user1)
    await db_session.commit()
    
    service = UserService(db_session)
    user_data = UserCreate(login="duplicate", password="hasHed_pass2", grade=2)
    
    with pytest.raises(UserAlreadyExistsException, match="already exists"):
        await service.create_user(user_data)


@pytest.mark.asyncio
async def test_get_user_info_success(db_session):
    user = User(login="testuser", hashed_password="hasHed_pass1", grade=1)
    db_session.add(user)
    await db_session.commit()
    
    service = UserService(db_session)
    user_info = await service.get_user_info(user.id)
    
    assert user_info.login == "testuser"
    assert user_info.grade == 1


@pytest.mark.asyncio
async def test_get_user_info_not_found(db_session):
    service = UserService(db_session)

    with pytest.raises(UserNotFoundException, match="doesn't exist"):
        await service.get_user_info(999)
    