# src/application/dto/fuel_record_dto.py

from dataclasses import dataclass
from datetime import datetime

from domain.value_objects.car_number import CarNumber
from domain.value_objects.liters import Liters


@dataclass
class FuelRecordDTO:
    """DTO для записи о заправке"""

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
    def from_user_input(
        cls,
        telegram_id: int,
        car_number: str,
        liters: float,
        timestamp: datetime = None
    ) -> 'FuelRecordDTO':
        """Создание DTO из пользовательского ввода"""
        return cls(
            telegram_id=telegram_id,
            car_number=CarNumber(car_number),
            liters=Liters(liters),
            timestamp=timestamp or datetime.now()
        )
