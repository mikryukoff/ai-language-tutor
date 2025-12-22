from sqlalchemy import select, func, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Type, TypeVar, Generic, Optional


ModelType = TypeVar("ModelType")
class BaseDAO(Generic[ModelType]):
    """Универсальный базовый DAO для всех моделей"""
    
    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def create(self, session: AsyncSession, **data) -> ModelType:
        """Создать одну запись"""
        instance = self.model(**data)
        session.add(instance)
        try:
            await session.commit()
            return instance
        except SQLAlchemyError:
            await session.rollback()
            raise

    async def create_many(self, session: AsyncSession, data_list: list[dict]) -> list[ModelType]:
        """Создать несколько записей за один раз"""
        if not data_list:
            return []
        
        instances = [self.model(**data) for data in data_list]
        session.add_all(instances)
        
        try:
            await session.commit()
            for instance in instances:
                await session.refresh(instance)
            return instances
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    async def get(self, session: AsyncSession, id: int) -> Optional[ModelType]:
        """Получить запись по ID"""
        return await session.get(self.model, id)

    async def get_all(
        self, 
        session: AsyncSession, 
        skip: int = 0, 
        limit: int = 100,
        **filters
    ) -> list[ModelType]:
        """Получить все записи с пагинацией и фильтрацией"""
        query = select(self.model)
        
        # Применяем фильтры
        if filters:
            query = query.filter_by(**filters)
            
        query = query.offset(skip).limit(limit)
        
        result = await session.execute(query)
        return result.scalars().all()

    async def find_one_or_none(self, session: AsyncSession, **filter_by) -> Optional[ModelType]:
        """Найти одну запись или None"""
        query = select(self.model).filter_by(**filter_by)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    async def find_all(self, session: AsyncSession, **filter_by) -> list[ModelType]:
        """Найти все записи по фильтру"""
        query = select(self.model).filter_by(**filter_by)
        result = await session.execute(query)
        return result.scalars().all()
    
    async def update(self, session: AsyncSession, instance: ModelType, **update_data) -> ModelType:
        """Обновить существующую запись"""
        try:
            # Обновляем атрибуты объекта
            for key, value in update_data.items():
                if hasattr(instance, key):
                    setattr(instance, key, value)
            
            # Коммитим изменения
            session.add(instance)
            await session.commit()
            await session.refresh(instance)
            return instance
            
        except SQLAlchemyError:
            await session.rollback()
            raise

    async def count(self, session: AsyncSession, **filters) -> int:
        """Посчитать количество записей"""
        query = select(func.count()).select_from(self.model)
        if filters:
            query = query.filter_by(**filters)
        result = await session.execute(query)
        return result.scalar_one()

    async def get_random(self, session: AsyncSession) -> Optional[ModelType]:
        """Получить случайную запись"""
        query = select(self.model).order_by(func.random()).limit(1)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    async def delete_many(self, session: AsyncSession, **filters) -> int:
        """Удалить несколько записей по фильтру"""
        try:
            # Создаем запрос на удаление с фильтрами
            stmt = delete(self.model)
            
            if filters:
                stmt = stmt.filter_by(**filters)
            
            result = await session.execute(stmt)
            await session.commit()
            
            # rowcount возвращает количество затронутых строк
            return result.rowcount
            
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    async def delete_all(self, session: AsyncSession) -> int:
        """Удалить все записи в таблице"""
        return await self.delete_many(session)

    async def delete(self, session: AsyncSession, **filter_by) -> Optional[ModelType]:
        """Удалить запись если она существует (проверка + удаление)"""
        instance = await self.find_one_or_none(session, **filter_by)
        
        if not instance:
            return None
        
        try:
            await session.delete(instance)
            await session.commit()
            return instance
        except SQLAlchemyError as e:
            await session.rollback()
            raise e