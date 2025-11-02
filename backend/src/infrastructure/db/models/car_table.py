# src/infrastructure/db/models/car_table.py

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Index, Integer, String

from .base import Base


class CarTable(Base):
    """Модель таблицы автомобилей"""

    __tablename__ = "cars"

    id = Column(Integer, primary_key=True)
    code = Column(String(64), unique=True, index=True, nullable=False)
    state_number = Column(String(32), index=True, nullable=False)
    vin = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    department = Column(String(100), nullable=True)
    region = Column(String(100), nullable=True)
    status = Column(String(50), nullable=True, default="Active")
    last_sync = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (Index("ix_car_number", "state_number"),)

    def to_domain(self) -> 'CarEntity':
        """Преобразование в доменную сущность"""
        from ....domain.entities.car_entity import CarEntity
        from ....domain.value_objects.car_number import CarNumber

        return CarEntity(
            code=self.code,
            state_number=CarNumber(self.state_number),
            vin=self.vin,
            model=self.model,
            department=self.department,
            region=self.region,
            status=self.status,
            last_sync=self.last_sync
        )

    @classmethod
    def from_domain(cls, car_entity: 'CarEntity') -> 'CarTable':
        """Создание из доменной сущности"""
        return cls(
            code=car_entity.code,
            state_number=str(car_entity.state_number),
            vin=car_entity.vin,
            model=car_entity.model,
            department=car_entity.department,
            region=car_entity.region,
            status=car_entity.status,
            last_sync=car_entity.last_sync
        )
