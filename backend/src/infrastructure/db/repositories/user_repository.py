# src/infrastructure/db/repositories/user_repository.py

from typing import Optional

from passlib.context import CryptContext
from sqlalchemy import func, select, update

from .base_repository import BaseRepository
from ..models.user_table import UserTable
from domain.entities.user_entity import UserEntity

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserRepository(BaseRepository[UserTable, UserEntity]):
    """Репозиторий для работы с пользователями"""

    def __init__(self, session_factory):
        super().__init__(session_factory, UserTable, UserEntity)

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[UserEntity]:
        """Получение пользователя по Telegram ID"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(UserTable).where(UserTable.telegram_id == telegram_id)
            )
            user_table = result.scalar_one_or_none()
            return user_table.to_domain() if user_table else None

    async def get_by_username(self, username: str) -> Optional[UserEntity]:
        """Получение пользователя по имени пользователя"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(UserTable).where(UserTable.username == username)
            )
            user_table = result.scalar_one_or_none()
            return user_table.to_domain() if user_table else None

    async def save(self, user_entity: UserEntity) -> UserEntity:
        """Сохранение пользователя"""
        async with self.session_factory() as session:
            # Проверяем существование по telegram_id
            existing_user = await self.get_by_telegram_id(user_entity.telegram_id)

            if existing_user:
                # Обновляем существующего пользователя
                user_table = UserTable.from_domain(user_entity)
                user_table.id = await self._get_table_id_by_telegram_id(user_entity.telegram_id)

                await session.merge(user_table)
                await session.commit()

                # Получаем обновленную запись
                updated_user = await self.get_by_telegram_id(user_entity.telegram_id)
                return updated_user

            # Создаем нового пользователя
            user_table = UserTable.from_domain(user_entity)
            session.add(user_table)
            await session.commit()
            await session.refresh(user_table)
            return user_table.to_domain()

    async def _get_table_id_by_telegram_id(self, telegram_id: int) -> Optional[int]:
        """Получение ID таблицы по Telegram ID"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(UserTable.id).where(UserTable.telegram_id == telegram_id)
            )
            return result.scalar_one_or_none()

    async def verify_password(self, username: str, plain_password: str) -> bool:
        """Проверка пароля пользователя"""
        user = await self.get_by_username(username)
        if not user:
            return False

        async with self.session_factory() as session:
            result = await session.execute(
                select(UserTable.password).where(UserTable.username == username)
            )
            hashed_password = result.scalar_one_or_none()

            if not hashed_password:
                return False

            return pwd_context.verify(plain_password, hashed_password)

    async def set_password(self, telegram_id: int, password: str) -> bool:
        """Установка пароля пользователя"""
        async with self.session_factory() as session:
            hashed_password = pwd_context.hash(password)
            stmt = (
                update(UserTable)
                .where(UserTable.telegram_id == telegram_id)
                .values(password=hashed_password)
            )
            result = await session.execute(stmt)
            await session.commit()
            return result.rowcount > 0
        
    async def get_count(self) -> int:
        """Получить количество пользователей в системе"""
        async with self.session_factory() as session:
            from infrastructure.db.models.user_table import UserTable
            result = await session.execute(select(func.count(UserTable.id)))
            return result.scalar()

    async def get_by_role(self, role: str) -> list:
        """Получить пользователей по роли"""
        async with self.session_factory() as session:
            from infrastructure.db.models.user_table import UserTable
            result = await session.execute(
                select(UserTable).where(UserTable.role == role)
            )
            users = result.scalars().all()
            return [user.to_entity() for user in users]
