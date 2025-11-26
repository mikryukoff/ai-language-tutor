import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from app.core.database import Base, get_db
from app.main import app


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Создаем event loop для тестов"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def engine():
    """Двигатель для тестовой БД"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=True)
    
    # Создаем таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(engine):
    """Тестовая сессия БД с правильным управлением транзакциями"""
    connection = await engine.connect()
    
    # Начинаем транзакцию
    transaction = await connection.begin()
    
    # Создаем сессию, привязанную к этой транзакции
    AsyncSessionLocal = async_sessionmaker(
        bind=connection,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    
    session = AsyncSessionLocal()
    
    try:
        yield session
    finally:
        # Закрываем сессию и откатываем транзакцию
        await session.close()
        await transaction.rollback()
        await connection.close()


@pytest.fixture
def override_get_db(db_session):
    """Переопределение зависимости get_db для FastAPI"""
    async def _override_get_db():
        yield db_session
    
    return _override_get_db


@pytest.fixture(autouse=True)
async def setup_test_db(override_get_db):
    """Настройка тестовой БД для всех тестов"""
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
async def clean_tables(db_session):
    """Автоматически очищает все таблицы перед каждым тестом"""
    tables = ["users"]
    
    for table in tables:
        await db_session.execute(text(f"DELETE FROM {table}"))
    await db_session.commit()
    
    yield