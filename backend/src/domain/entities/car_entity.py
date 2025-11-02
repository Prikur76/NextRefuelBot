# src/domain/entities/car_entity.py

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from domain.value_objects.car_number import CarNumber


@dataclass
class CarEntity:
    """Сущность автомобиля"""

    code: str
    state_number: CarNumber
    vin: Optional[str]
    model: Optional[str]
    department: Optional[str]
    region: Optional[str]
    status: str
    last_sync: datetime

    def __post_init__(self):
        if not self.code:
            raise ValueError("Car code is required")

        statuses = ["Active", "Inactive", "Maintenance"]
        if self.status not in statuses:
            raise ValueError(f"Invalid status: {self.status}")

    @classmethod
    def create_from_external(
        cls,
        code: str,
        state_number: str,
        vin: Optional[str] = None,
        model: Optional[str] = None,
        department: Optional[str] = None,
        region: Optional[str] = None,
        status: str = "Active"
    ) -> 'CarEntity':
        """Создание автомобиля из внешних данных (1С:Элемент)"""
        return cls(
            code=code,
            state_number=CarNumber(state_number),
            vin=vin,
            model=model,
            department=department,
            region=region,
            status=status,
            last_sync=datetime.now()
        )

    def update_from_external(
        self,
        vin: Optional[str] = None,
        model: Optional[str] = None,
        department: Optional[str] = None,
        region: Optional[str] = None,
        status: Optional[str] = None
    ) -> bool:
        """Обновление данных автомобиля из внешних источников"""
        changed = False

        if vin is not None and self.vin != vin:
            self.vin = vin
            changed = True

        if model is not None and self.model != model:
            self.model = model
            changed = True

        if department is not None and self.department != department:
            self.department = department
            changed = True

        if region is not None and self.region != region:
            self.region = region
            changed = True

        if status is not None and self.status != status:
            statuses = ["Active", "Inactive", "Maintenance"]
            if status not in statuses:
                raise ValueError(f"Invalid status: {status}")
            self.status = status
            changed = True

        if changed:
            self.last_sync = datetime.now()

        return changed

    def is_active(self) -> bool:
        """Проверка, активен ли автомобиль"""
        return self.status == "Active"

    def activate(self) -> None:
        """Активация автомобиля"""
        self.status = "Active"
        self.last_sync = datetime.now()

    def deactivate(self) -> None:
        """Деактивация автомобиля"""
        self.status = "Inactive"
        self.last_sync = datetime.now()

    def set_maintenance(self) -> None:
        """Установка статуса 'На обслуживании'"""
        self.status = "Maintenance"
        self.last_sync = datetime.now()
