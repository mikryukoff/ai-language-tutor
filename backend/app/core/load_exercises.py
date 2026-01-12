from sqlalchemy.ext.asyncio import AsyncSession
import os
import json
from app.domains.exercises.schemas import ReadingSchema, EssaySchema
from app.domains.exercises.services import ReadingService, EssayService

async def load_reading_exercises_from_json(json_file_path: str, session: AsyncSession):
    """Загружает упражнения из JSON файла в БД"""
    try:
        # Загружаем данные из JSON файла
        with open(json_file_path, 'r', encoding='utf-8') as file:
            exercises_data: list[dict[str, str]] = json.load(file)
        
        created_count = 0
        
        # Обрабатываем каждое упражнение
        for exercise_data in exercises_data:
            try:
                # Упражнение на чтение
                reading_schema = ReadingSchema(**exercise_data)

                reading_service = ReadingService(session)
                
                # Создаем запись
                await reading_service.delete_all()
                await reading_service.create_exercise(reading_schema)
                
                created_count += 1
                print(f"✓ Добавлено упражнение на чтение: {exercise_data['content'][:50]}...")
            except Exception as e:
                print(f"✗ Ошибка при добавлении упражнения: {e}")
                await session.rollback()
                continue
        
        # Фиксируем изменения
        await session.commit()
        print(f"\n✅ Успешно добавлено {created_count} упражнений из {len(exercises_data)}")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        await session.rollback()
        raise
    
    finally:
        await session.close()


async def load_essay_exercises_from_json(json_file_path: str, session: AsyncSession):
    """Загружает упражнения из JSON файла в БД"""
    try:
        # Загружаем данные из JSON файла
        with open(json_file_path, 'r', encoding='utf-8') as file:
            exercises_data: list[dict[str, str]] = json.load(file)
        
        created_count = 0
        
        # Обрабатываем каждое упражнение
        for exercise_data in exercises_data:
            try:
                # Упражнение на сочинение
                essay_schema = EssaySchema(**exercise_data)

                essay_service = EssayService(session)
                
                # Создаем запись
                await essay_service.delete_all()
                await essay_service.create_exercise(essay_schema)
                
                created_count += 1
                print(f"✓ Добавлено упражнение на сочинение: {essay_schema.essay_theme}")
            except Exception as e:
                print(f"✗ Ошибка при добавлении упражнения: {e}")
                await session.rollback()
                continue
        
        # Фиксируем изменения
        await session.commit()
        print(f"\n✅ Успешно добавлено {created_count} упражнений из {len(exercises_data)}")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        await session.rollback()
        raise
    
    finally:
        await session.close()


async def load_exercises(session: AsyncSession):
    reading_file_path = "app/reading_exercises.json"
    essay_file_path = "app/essay_exercises.json"
    try:
        # Проверяем существование файлов перед загрузкой
        if not os.path.exists(reading_file_path):
            print(f"⚠️  Файл {reading_file_path} не найден, пропускаем...")
        else:
            await load_reading_exercises_from_json(reading_file_path, session)
        
        if not os.path.exists(essay_file_path):
            print(f"⚠️  Файл {essay_file_path} не найден, пропускаем...")
        else:
            await load_essay_exercises_from_json(essay_file_path, session)
            
    except Exception as e:
        print(f"❌ Ошибка при загрузке упражнений: {e}")
        raise
