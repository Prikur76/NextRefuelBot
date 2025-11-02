# src/core/config/database.py

import contextlib
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from .settings import settings


class DatabaseManager:
    """Менеджер базы данных"""

    def __init__(self):
        self.engine = None
        self.session_factory = None
        self._base = declarative_base()

    def init_database(self) -> None:
        """Инициализация подключения к базе данных"""
        self.engine = create_async_engine(
            settings.get_database_url(),
            echo=settings.database.echo,
            pool_pre_ping=True,
            pool_recycle=3600
        )

        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False
        )

    async def close_database(self) -> None:
        """Закрытие подключения к базе данных"""
        if self.engine:
            await self.engine.dispose()

    @contextlib.asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Контекстный менеджер для получения сессии"""
        if not self.session_factory:
            raise RuntimeError("Database not initialized")

        session = self.session_factory()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    async def create_tables(self) -> None:
        """Создание таблиц в базе данных"""
        from infrastructure.db.models import Base

        if not self.engine:
            raise RuntimeError("Database not initialized")

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def drop_tables(self) -> None:
        """Удаление таблиц из базы данных"""
        from infrastructure.db.models import Base

        if not self.engine:
            raise RuntimeError("Database not initialized")

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    async def health_check(self) -> bool:
        """Проверка здоровья базы данных"""
        try:
            async with self.get_session() as session:
                await session.execute("SELECT 1")
            return True
        except Exception:
            return False


# Глобальный экземпляр менеджера БД
db_manager = DatabaseManager()


# Функции для обратной совместимости
def get_session_factory():
    """Получение фабрики сессий (для обратной совместимости)"""
    return db_manager.session_factory


async def get_session():
    """Асинхронный генератор сессии (для зависимостей FastAPI)"""
    async with db_manager.get_session() as session:
        yield session
