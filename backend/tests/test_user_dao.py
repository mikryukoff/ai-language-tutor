import pytest
from app.domains.users.models import User
from app.domains.users.dao import UserDAO


@pytest.mark.asyncio
async def test_user_dao_create(db_session):
    user_dao = UserDAO()
    
    user = await user_dao.create(
        db_session, 
        login="daotest", 
        hashed_password="pass", 
        grade=1
    )
    
    assert user.id is not None
    assert user.login == "daotest"


@pytest.mark.asyncio
async def test_user_dao_get_users_login_id(db_session):
    user1 = User(login="user1", hashed_password="pass1", grade=1)
    user2 = User(login="user2", hashed_password="pass2", grade=2)
    db_session.add_all([user1, user2])
    await db_session.commit()
    
    user_dao = UserDAO()
    login_id_list = await user_dao.get_users_login_id(db_session)
    
    assert len(login_id_list) == 2
    assert any(login == "user1" for _, login in login_id_list)