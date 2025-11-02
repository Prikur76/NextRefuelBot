# src/application/queries/region_queries.py

from domain.entities.zone_entity import RegionEntity
from infrastructure.db.repositories.region_repository import RegionRepository
from infrastructure.db.repositories.zone_repository import ZoneRepository


class GetUserAccessibleRegionsQuery:
    """Запрос для получения регионов, доступных пользователю"""

    def __init__(self, permission_service):
        self.permission_service = permission_service

    async def execute(self, user) -> list[RegionEntity]:
        """Получение доступных регионов"""
        return await self.permission_service.get_accessible_regions(user)


class GetRegionsByZoneQuery:
    """Запрос для получения регионов по зоне"""

    def __init__(self, region_repository: RegionRepository):
        self.region_repository = region_repository

    async def execute(self, zone_id: int) -> list[RegionEntity]:
        """Получение регионов зоны"""
        return await self.region_repository.get_by_zone_id(zone_id)


class GetAllZonesWithRegionsQuery:
    """Запрос для получения всех зон с регионами"""

    def __init__(self, zone_repository: ZoneRepository):
        self.zone_repository = zone_repository

    async def execute(self) -> list[dict]:
        """Получение структуры зон и регионов"""
        return await self.zone_repository.get_zones_with_regions()
