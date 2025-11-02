# src/domain/entities/zone_entity.py

from dataclasses import dataclass
from typing import Optional


@dataclass
class ZoneEntity:
    """Сущность зоны"""

    id: int
    name: str
    code: Optional[str] = None
    description: Optional[str] = None

    def __post_init__(self):
        if not self.name:
            raise ValueError("Zone name is required")


@dataclass
class RegionEntity:
    """Сущность региона"""

    id: int
    name: str
    code: Optional[str] = None
    zone_id: Optional[int] = None
    description: Optional[str] = None

    def __post_init__(self):
        if not self.name:
            raise ValueError("Region name is required")
