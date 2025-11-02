# src/infrastructure/db/models/fuel_record_table.py

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from . import Base


class FuelRecordTable(Base):
    """Модель таблицы записей о заправках"""

    __tablename__ = "fuel_records"

    id = Column(Integer, primary_key=True)
    car_number = Column(String(32), nullable=False)
    liters = Column(Float, nullable=False)
    dt = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("UserTable", back_populates="fuel_records")

    def to_domain(self) -> 'FuelRecordEntity':
        """Преобразование в доменную сущность"""
        from ....domain.entities.fuel_record_entity import FuelRecordEntity
        from ....domain.value_objects.car_number import CarNumber
        from ....domain.value_objects.liters import Liters

        return FuelRecordEntity(
            id=self.id,
            telegram_id=self.user.telegram_id,
            car_number=CarNumber(self.car_number),
            liters=Liters(self.liters),
            timestamp=self.dt
        )

    @classmethod
    def from_domain(cls, fuel_entity: 'FuelRecordEntity', user_id: int) -> 'FuelRecordTable':
        """Создание из доменной сущности"""
        return cls(
            car_number=str(fuel_entity.car_number),
            liters=float(fuel_entity.liters.value),
            dt=fuel_entity.timestamp,
            user_id=user_id,
            created_at=datetime.now(timezone.utc)
        )
