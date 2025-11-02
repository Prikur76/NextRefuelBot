# src/application/queries/get_whitelist_stats_query.py

from infrastructure.db.repositories.allowed_user_repository import AllowedUserRepository


class GetWhitelistStatsQuery:
    """Запрос для получения статистики белого списка"""

    def __init__(self, allowed_user_repository: AllowedUserRepository):
        self.allowed_user_repository = allowed_user_repository

    async def execute(self) -> dict[str, int]:
        """Получение статистики"""
        return await self.allowed_user_repository.get_user_stats()
