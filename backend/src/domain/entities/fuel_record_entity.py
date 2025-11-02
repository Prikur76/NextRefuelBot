# src/domain/entities/fuel_record_entity.py

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from domain.value_objects.car_number import CarNumber
from domain.value_objects.liters import Liters


@dataclass
class FuelRecordEntity:
    """Сущность записи о заправке"""

    id: Optional[int]
    telegram_id: int
    car_number: CarNumber
    liters: Liters
    timestamp: datetime

    def __post_init__(self):
        if not self.telegram_id:
            raise ValueError("Telegram ID is required")

        if self.timestamp > datetime.now():
            raise ValueError("Timestamp cannot be in the future")

    @classmethod
    def create(
        cls,
        telegram_id: int,
        car_number: str,
        liters: float,
        timestamp: Optional[datetime] = None
    ) -> 'FuelRecordEntity':
        """Создание новой записи о заправке"""
        return cls(
            id=None,
            telegram_id=telegram_id,
            car_number=CarNumber(car_number),
            liters=Liters(liters),
            timestamp=timestamp or datetime.now()
        )

    def is_recent(self, hours: int = 24) -> bool:
        """Проверка, является ли запись недавней"""
        time_diff = datetime.now() - self.timestamp
        return time_diff.total_seconds() <= hours * 3600

    def get_formatted_timestamp(self) -> str:
        """Получение отформатированной даты и времени"""
        return self.timestamp.strftime("%d.%m.%Y %H:%M")
