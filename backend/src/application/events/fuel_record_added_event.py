# src/application/events/fuel_record_added_event.py

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from domain.value_objects.car_number import CarNumber
from domain.value_objects.liters import Liters


@dataclass
class FuelRecordAddedEvent:
    """Событие добавления записи о заправке"""

    record_id: Optional[int]
    telegram_id: int
    car_number: CarNumber
    liters: Liters
    timestamp: datetime
    event_timestamp: datetime = None

    def __post_init__(self):
        if self.event_timestamp is None:
            self.event_timestamp = datetime.now()

    def get_event_data(self) -> dict:
        """Получение данных события"""
        return {
            'record_id': self.record_id,
            'telegram_id': self.telegram_id,
            'car_number': str(self.car_number),
            'liters': float(self.liters.value),
            'timestamp': self.timestamp.isoformat(),
            'event_timestamp': self.event_timestamp.isoformat()
        }
