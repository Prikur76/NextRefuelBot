# src/infrastructure/db/repositories/allowed_user_repository.py

from typing import Optional

from sqlalchemy import select, update

from .base_repository import BaseRepository
from ..models.allowed_user_table import AllowedUserTable
from domain.entities.allowed_user_entity import AllowedUserEntity


class AllowedUserRepository(BaseRepository[AllowedUserTable, AllowedUserEntity]):
    """Репозиторий для работы с разрешенными пользователями"""

    def __init__(self, session_factory):
        super().__init__(session_factory, AllowedUserTable, AllowedUserEntity)

    async def is_user_allowed(self, telegram_id: int) -> bool:
        """Проверка, разрешен ли пользователь"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(AllowedUserTable)
                .where(
                    AllowedUserTable.telegram_id == telegram_id,
                    AllowedUserTable.is_active == True
                )
            )
            user = result.scalar_one_or_none()
            return user is not None

    async def get_allowed_users(self, active_only: bool = True) -> list[AllowedUserEntity]:
        """Получение списка всех разрешенных пользователей"""
        async with self.session_factory() as session:
            query = select(AllowedUserTable)
            if active_only:
                query = query.where(AllowedUserTable.is_active == True)

            result = await session.execute(query)
            users = result.scalars().all()
            return [user.to_domain() for user in users]

    async def add_user(
        self,
        telegram_id: int,
        added_by: int,
        full_name: Optional[str] = None,
        username: Optional[str] = None,
        department: Optional[str] = None,
        region: Optional[str] = None,
        notes: Optional[str] = None
    ) -> AllowedUserEntity:
        """Добавление пользователя в белый список"""
        async with self.session_factory() as session:
            # Проверяем, существует ли уже пользователь
            existing = await session.execute(
                select(AllowedUserTable).where(AllowedUserTable.telegram_id == telegram_id)
            )
            existing_user = existing.scalar_one_or_none()

            if existing_user:
                # Активируем существующего пользователя
                existing_user.is_active = True
                existing_user.full_name = full_name or existing_user.full_name
                existing_user.username = username or existing_user.username
                existing_user.department = department or existing_user.department
                existing_user.region = region or existing_user.region
                existing_user.notes = notes or existing_user.notes

                await session.commit()
                await session.refresh(existing_user)
                return existing_user.to_domain()

            # Создаем нового пользователя
            from datetime import datetime, timezone
            new_user = AllowedUserTable(
                telegram_id=telegram_id,
                full_name=full_name,
                username=username,
                department=department,
                region=region,
                is_active=True,
                added_by=added_by,
                added_at=datetime.now(timezone.utc),
                notes=notes
            )
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            return new_user.to_domain()

    async def deactivate_user(self, telegram_id: int) -> bool:
        """Деактивация пользователя"""
        async with self.session_factory() as session:
            result = await session.execute(
                update(AllowedUserTable)
                .where(AllowedUserTable.telegram_id == telegram_id)
                .values(is_active=False)
            )
            await session.commit()
            return result.rowcount > 0

    async def activate_user(self, telegram_id: int) -> bool:
        """Активация пользователя"""
        async with self.session_factory() as session:
            result = await session.execute(
                update(AllowedUserTable)
                .where(AllowedUserTable.telegram_id == telegram_id)
                .values(is_active=True)
            )
            await session.commit()
            return result.rowcount > 0

    async def get_user_stats(self) -> dict[str, int]:
        """Получение статистики по пользователям"""
        async with self.session_factory() as session:
            # Общее количество
            total_result = await session.execute(select(AllowedUserTable))
            total = len(total_result.scalars().all())

            # Активные
            active_result = await session.execute(
                select(AllowedUserTable).where(AllowedUserTable.is_active == True)
            )
            active = len(active_result.scalars().all())

            # Неактивные
            inactive = total - active

            return {
                'total': total,
                'active': active,
                'inactive': inactive
            }
