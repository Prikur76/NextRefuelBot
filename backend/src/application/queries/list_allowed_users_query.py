# src/application/queries/list_allowed_users_query.py

from domain.entities.allowed_user_entity import AllowedUserEntity
from infrastructure.db.repositories.allowed_user_repository import AllowedUserRepository


class ListAllowedUsersQuery:
    """Запрос для получения списка разрешенных пользователей"""

    def __init__(self, allowed_user_repository: AllowedUserRepository):
        self.allowed_user_repository = allowed_user_repository

    async def execute(self, active_only: bool = True) -> list[AllowedUserEntity]:
        """Получение списка пользователей"""
        return await self.allowed_user_repository.get_allowed_users(active_only)
