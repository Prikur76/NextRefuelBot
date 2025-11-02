# src/domain/services/fuel_validation_service.py

from datetime import datetime

from ..entities.car_entity import CarEntity
from ..entities.fuel_record_entity import FuelRecordEntity
from ..value_objects.liters import Liters


class FuelValidationService:
    """Сервис для валидации данных о заправках"""

    def __init__(self, max_liters_per_refuel: float = 100.0, min_refuel_interval: int = 5):
        self.max_liters_per_refuel = max_liters_per_refuel
        self.min_refuel_interval = min_refuel_interval  # в минутах

    def validate_fuel_amount(self, liters: Liters) -> bool:
        """Валидация количества топлива"""
        min_liters_per_refuel = 0.1
        return min_liters_per_refuel <= liters.value <= self.max_liters_per_refuel

    def validate_refuel_frequency(
        self,
        user_records: list[FuelRecordEntity],
        new_record_timestamp: datetime
    ) -> bool:
        """Проверка частоты заправок для предотвращения спама"""
        if not user_records:
            return True

        # Находим последнюю заправку пользователя
        latest_record = max(user_records, key=lambda x: x.timestamp)
        time_diff = new_record_timestamp - latest_record.timestamp

        return time_diff.total_seconds() >= self.min_refuel_interval * 60

    def validate_car_activity(self, car: CarEntity) -> bool:
        """Проверка, активен ли автомобиль для заправки"""
        return car.is_active()

    def validate_daily_limit(
        self,
        user_records: list[FuelRecordEntity],
        new_liters: Liters,
        daily_limit: float = 500.0
    ) -> bool:
        """Проверка дневного лимита заправок"""
        today = datetime.now().date()
        today_records = [
            record for record in user_records
            if record.timestamp.date() == today
        ]

        today_total = sum(record.liters.value for record in today_records)
        return today_total + new_liters.value <= daily_limit

    def validate_comprehensive(
        self,
        liters: Liters,
        car: CarEntity,
        user_records: list[FuelRecordEntity],
        new_record_timestamp: datetime
    ) -> tuple[bool, str]:
        """Комплексная валидация заправки"""
        if not self.validate_fuel_amount(liters):
            return False, f"Некорректное количество топлива: {liters.value} л"

        if not self.validate_car_activity(car):
            return False, f"Автомобиль {car.state_number} не активен"

        if not self.validate_refuel_frequency(user_records, new_record_timestamp):
            return False, "Слишком частые заправки"

        if not self.validate_daily_limit(user_records, liters):
            return False, "Превышен дневной лимит заправок"

        return True, "Валидация пройдена"
