# src/infrastructure/db/models/region_table.py

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from . import Base


class RegionTable(Base):
    """Модель таблицы регионов"""

    __tablename__ = "regions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=True)
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=True)
    description = Column(Text, nullable=True)

    zone = relationship("ZoneTable", back_populates="regions")
    users = relationship("UserTable", back_populates="region")

    def to_domain(self) -> 'RegionEntity':
        """Преобразование в доменную сущность"""
        from ....domain.entities.zone_entity import RegionEntity
        return RegionEntity(
            id=self.id,
            name=self.name,
            code=self.code,
            zone_id=self.zone_id,
            description=self.description
        )

    @classmethod
    def from_domain(cls, entity: 'RegionEntity') -> 'RegionTable':
        """Создание из доменной сущности"""
        return cls(
            id=entity.id,
            name=entity.name,
            code=entity.code,
            zone_id=entity.zone_id,
            description=entity.description
        )
