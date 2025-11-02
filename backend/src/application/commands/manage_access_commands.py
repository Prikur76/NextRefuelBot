# src/application/commands/manage_access_commands.py

from typing import Optional

from domain.entities.allowed_user_entity import AllowedUserEntity
from infrastructure.db.repositories.allowed_user_repository import AllowedUserRepository


class AddUserToWhitelistCommand:
    """Команда для добавления пользователя в белый список"""

    def __init__(self, allowed_user_repository: AllowedUserRepository):
        self.allowed_user_repository = allowed_user_repository

    async def execute(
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

        # Проверяем, не добавлен ли уже пользователь
        existing_allowed = await self.allowed_user_repository.is_user_allowed(telegram_id)
        if existing_allowed:
            raise ValueError(f"Пользователь {telegram_id} уже есть в белом списке")

        # Добавляем пользователя
        user = await self.allowed_user_repository.add_user(
            telegram_id=telegram_id,
            added_by=added_by,
            full_name=full_name,
            username=username,
            department=department,
            region=region,
            notes=notes
        )

        return user


class RemoveUserFromWhitelistCommand:
    """Команда для удаления пользователя из белого списка"""

    def __init__(self, allowed_user_repository: AllowedUserRepository):
        self.allowed_user_repository = allowed_user_repository

    async def execute(self, telegram_id: int) -> bool:
        """Удаление пользователя из белого списка (деактивация)"""
        return await self.allowed_user_repository.deactivate_user(telegram_id)


class GetWhitelistStatsQuery:
    """Запрос для получения статистики белого списка"""

    def __init__(self, allowed_user_repository: AllowedUserRepository):
        self.allowed_user_repository = allowed_user_repository

    async def execute(self) -> dict[str, int]:
        """Получение статистики"""
        return await self.allowed_user_repository.get_user_stats()


class ListAllowedUsersQuery:
    """Запрос для получения списка разрешенных пользователей"""

    def __init__(self, allowed_user_repository: AllowedUserRepository):
        self.allowed_user_repository = allowed_user_repository

    async def execute(self, active_only: bool = True) -> list[AllowedUserEntity]:
        """Получение списка пользователей"""
        return await self.allowed_user_repository.get_allowed_users(active_only)
