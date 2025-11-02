# src/infrastructure/db/models/zone_table.py

from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship

from .base import Base
from domain.entities.zone_entity import ZoneEntity


class ZoneTable(Base):
    """Модель таблицы зон"""

    __tablename__ = "zones"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=True)
    description = Column(Text, nullable=True)

    users = relationship("UserTable", back_populates="zone")
    regions = relationship("RegionTable", back_populates="zone", cascade="all, delete-orphan")

    def to_domain(self) -> ZoneEntity:
        """Преобразование в доменную сущность"""
        return ZoneEntity(
            id=self.id,
            name=self.name,
            code=self.code,
            description=self.description
        )

    @classmethod
    def from_domain(cls, entity: ZoneEntity) -> 'ZoneTable':
        """Создание из доменной сущности"""
        return cls(
            id=entity.id,
            name=entity.name,
            code=entity.code,
            description=entity.description
        )
