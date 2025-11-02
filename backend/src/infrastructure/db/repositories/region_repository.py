# src/infrastructure/db/repositories/region_repository.py

from typing import Optional

from sqlalchemy import select

from .base_repository import BaseRepository
from ..models.region_table import RegionTable
from ..models.zone_table import ZoneTable
from domain.entities.zone_entity import RegionEntity, ZoneEntity


class RegionRepository(BaseRepository[ZoneTable, ZoneEntity]):
    """Репозиторий для работы с регионами"""

    def __init__(self, session_factory):
        super().__init__(session_factory, RegionTable, RegionEntity)

    async def get_by_zone_id(self, zone_id: int) -> list[RegionEntity]:
        """Получение регионов по ID зоны"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(RegionTable).where(RegionTable.zone_id == zone_id)
            )
            regions = result.scalars().all()
            return [region.to_domain() for region in regions]

    async def get_by_ids(self, region_ids: list[int]) -> list[RegionEntity]:
        """Получение регионов по списку ID"""
        if not region_ids:
            return []

        async with self.session_factory() as session:
            result = await session.execute(
                select(RegionTable).where(RegionTable.id.in_(region_ids))
            )
            regions = result.scalars().all()
            return [region.to_domain() for region in regions]

    async def get_user_accessible_regions(
        self,
        user_region_id: Optional[int],
        user_zone_id: Optional[int]) -> list[RegionEntity]:
        """Получение регионов, доступных пользователю"""
        if user_region_id:
            # Пользователь привязан к конкретному региону - видит только его
            region = await self.get_by_id(user_region_id)
            return [region] if region else []

        if user_zone_id:
            # Зональный администратор - видит все регионы в своей зоне
            return await self.get_by_zone_id(user_zone_id)

        # Главный администратор или пользователь без привязки
        return await self.get_all()
