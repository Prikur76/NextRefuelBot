# src/infrastructure/db/repositories/zone_repository.py

from sqlalchemy import select

from .base_repository import BaseRepository
from ..models.zone_table import ZoneTable
from domain.entities.zone_entity import RegionEntity, ZoneEntity
from infrastructure.db.models.region_table import RegionTable


class ZoneRepository(BaseRepository[ZoneTable, ZoneEntity]):
    """Репозиторий для работы с зонами"""

    def __init__(self, session_factory):
        super().__init__(session_factory, ZoneTable, ZoneEntity)

    async def get_regions_by_zone_id(self, zone_id: int) -> list[RegionEntity]:
        """Получение всех регионов в зоне"""
        from .region_repository import RegionRepository
        region_repo = RegionRepository(self.session_factory)
        return await region_repo.get_by_zone_id(zone_id)

    async def get_zones_with_regions(self) -> list[dict]:
        """Получение зон с вложенными регионами"""
        async with self.session_factory() as session:
            # Получаем все зоны
            zones_result = await session.execute(select(ZoneTable))
            zones = zones_result.scalars().all()

            # Для каждой зоны получаем регионы
            zones_with_regions = []
            for zone in zones:
                regions_result = await session.execute(
                    select(RegionTable).where(RegionTable.zone_id == zone.id)
                )
                regions = regions_result.scalars().all()

                zones_with_regions.append({
                    'zone': zone.to_domain(),
                    'regions': [region.to_domain() for region in regions]
                })

            return zones_with_regions
