# src/application/dto/car_sync_dto.py

from dataclasses import dataclass
from typing import Any


@dataclass
class CarSyncDTO:
    """DTO для данных автомобиля из внешней системы"""

    code: str
    state_number: str
    vin: str = None
    model: str = None
    department: str = None
    region: str = None
    status: str = "Active"


@dataclass
class CarSyncResultDTO:
    """DTO для результата синхронизации автомобилей"""

    added: int
    updated: int
    errors: int
    total: int

    @property
    def success_rate(self) -> float:
        """Процент успешных операций"""
        if self.total == 0:
            return 0.0
        successful = self.added + self.updated
        return (successful / self.total) * 100

    def to_dict(self) -> dict[str, Any]:
        """Преобразование в словарь"""
        return {
            'added': self.added,
            'updated': self.updated,
            'errors': self.errors,
            'total': self.total,
            'success_rate': self.success_rate
        }
