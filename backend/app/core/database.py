from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime
from app.core.config import load_config
# from app.domains.exercises.schemas import ReadingSchema, EssaySchema
# from app.domains.exercises.services import ReadingService, EssayService
import datetime as dt
# import json
# import asyncio


class Base(DeclarativeBase):
    """Базовый класс для всех моделей"""
    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow, nullable=False)

    def to_dict(self) -> dict:
        """Конвертация объекта в словарь"""
        return {c.key: getattr(self, c.key) for c in self.__table__.columns}


# Конфигурация
config = load_config()

# Двигатель БД
engine = create_async_engine(
    url=(
        f"mysql+aiomysql://{config.database.user}:{config.database.password}"
        f"@{config.database.host}:{config.database.db_port}/{config.database.db_name}"
    ),
    pool_pre_ping=True,  # Проверять соединение перед использованием
    pool_recycle=300,    # Пересоздавать соединения каждые 300 секунд
)

# Фабрика сессий
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncSession:
    """
    Dependency Injection для FastAPI.
    Использование: db: AsyncSession = Depends(get_db)
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()  # Автокоммит если не было исключений
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    """Создание всех таблиц (для миграций или тестов)"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_tables():
    """Удаление всех таблиц (для тестов)"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# async def load_reading_exercises_from_json(json_file_path: str):
#     """Загружает упражнения из JSON файла в БД"""
#     async with AsyncSessionLocal() as session:
#         try:
#             # Загружаем данные из JSON файла
#             with open(json_file_path, 'r', encoding='utf-8') as file:
#                 exercises_data: list[dict[str, str]] = json.load(file)
            
#             created_count = 0
            
#             # Обрабатываем каждое упражнение
#             for exercise_data in exercises_data:
#                 try:
#                     # Упражнение на чтение
#                     reading_schema = ReadingSchema(**exercise_data)

#                     reading_service = ReadingService(session)
                    
#                     # Создаем запись
#                     await reading_service.create_exercise(reading_schema)
                    
#                     created_count += 1
#                     print(f"✓ Добавлено упражнение на чтение: {exercise_data['content'][:50]}...")
#                 except Exception as e:
#                     print(f"✗ Ошибка при добавлении упражнения: {e}")
#                     await session.rollback()
#                     continue
            
#             # Фиксируем изменения
#             await session.commit()
#             print(f"\n✅ Успешно добавлено {created_count} упражнений из {len(exercises_data)}")
            
#         except Exception as e:
#             print(f"❌ Ошибка: {e}")
#             await session.rollback()
#             raise
        
#         finally:
#             await session.close()
#             await engine.dispose()


# async def load_essay_exercises_from_json(json_file_path: str):
#     """Загружает упражнения из JSON файла в БД"""
#     async with AsyncSessionLocal() as session:
#         try:
#             # Загружаем данные из JSON файла
#             with open(json_file_path, 'r', encoding='utf-8') as file:
#                 exercises_data: list[dict[str, str]] = json.load(file)
            
#             created_count = 0
            
#             # Обрабатываем каждое упражнение
#             for exercise_data in exercises_data:
#                 try:
#                     # Упражнение на сочинение
#                     essay_schema = EssaySchema(**exercise_data)

#                     essay_service = EssayService(session)
                    
#                     # Создаем запись
#                     await essay_service.create_exercise(essay_schema)
                    
#                     created_count += 1
#                     print(f"✓ Добавлено упражнение на сочинение: {essay_schema.essay_theme}")
#                 except Exception as e:
#                     print(f"✗ Ошибка при добавлении упражнения: {e}")
#                     await session.rollback()
#                     continue
            
#             # Фиксируем изменения
#             await session.commit()
#             print(f"\n✅ Успешно добавлено {created_count} упражнений из {len(exercises_data)}")
            
#         except Exception as e:
#             print(f"❌ Ошибка: {e}")
#             await session.rollback()
#             raise
        
#         finally:
#             await session.close()
#             await engine.dispose()


# async def load_exercises(reading_path, essay_path):
#     """Точка входа в программу"""
    
#     try:
#         await load_reading_exercises_from_json(reading_path)
#         await load_essay_exercises_from_json(essay_path)
#     except FileNotFoundError:
#         print("❌ Файл не найден")
#     except json.JSONDecodeError:
#         print("❌ Ошибка парсинга JSON файла")


# if __name__ == "__main__":
#     asyncio.run(load_exercises("reading_exercises.json", "essay_exercises.json"))