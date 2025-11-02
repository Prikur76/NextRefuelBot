# src/infrastructure/db/repositories/base_repository.py

from typing import Generic, Optional, TypeVar

from sqlalchemy import select

TTable = TypeVar('TTable')
TEntity = TypeVar('TEntity')


class BaseRepository(Generic[TTable, TEntity]):
    """Базовый репозиторий с общими операциями CRUD"""

    def __init__(self, session_factory, table_class, entity_class):
        self.session_factory = session_factory
        self.table_class = table_class
        self.entity_class = entity_class

    async def get_by_id(self, id: int) -> Optional[TEntity]:
        """Получение сущности по ID"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(self.table_class).where(self.table_class.id == id)
            )
            table_obj = result.scalar_one_or_none()
            return table_obj.to_domain() if table_obj else None

    async def get_all(self) -> list[TEntity]:
        """Получение всех сущностей"""
        async with self.session_factory() as session:
            result = await session.execute(select(self.table_class))
            table_objs = result.scalars().all()
            return [obj.to_domain() for obj in table_objs]

    async def save(self, entity: TEntity) -> TEntity:
        """Сохранение сущности (абстрактный метод)"""
        raise NotImplementedError("Save method must be implemented in subclass")

    async def delete(self, id: int) -> bool:
        """Удаление сущности по ID"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(self.table_class).where(self.table_class.id == id)
            )
            table_obj = result.scalar_one_or_none()

            if table_obj:
                await session.delete(table_obj)
                await session.commit()
                return True

            return False
