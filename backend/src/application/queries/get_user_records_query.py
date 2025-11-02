# src/application/queries/get_user_records_query.py

from datetime import date
from typing import Optional

from domain.entities.fuel_record_entity import FuelRecordEntity
from infrastructure.db.repositories.fuel_record_repository import FuelRecordRepository


class GetUserRecordsQuery:
    """Запрос для получения записей о заправках пользователя"""

    def __init__(self, fuel_record_repository: FuelRecordRepository):
        self.fuel_record_repository = fuel_record_repository

    async def execute(
        self,
        user_id: int,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        car_number: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> list[FuelRecordEntity]:
        """Получение записей о заправках с фильтрацией"""

        # Получаем все записи пользователя
        records = await self.fuel_record_repository.get_by_user(user_id)

        # Применяем фильтры
        filtered_records = self._apply_filters(records, date_from, date_to, car_number)

        # Сортируем по дате (сначала новые)
        filtered_records.sort(key=lambda x: x.timestamp, reverse=True)

        # Применяем пагинацию
        if limit is not None:
            start = offset or 0
            end = start + limit
            filtered_records = filtered_records[start:end]

        return filtered_records

    def _apply_filters(
        self,
        records: list[FuelRecordEntity],
        date_from: Optional[date],
        date_to: Optional[date],
        car_number: Optional[str]
    ) -> list[FuelRecordEntity]:
        """Применение фильтров к списку записей"""
        filtered = records

        # Фильтр по дате начала
        if date_from:
            filtered = [r for r in filtered if r.timestamp.date() >= date_from]

        # Фильтр по дате окончания
        if date_to:
            filtered = [r for r in filtered if r.timestamp.date() <= date_to]

        # Фильтр по номеру автомобиля
        if car_number:
            filtered = [r for r in filtered if str(r.car_number) == car_number.upper()]

        return filtered

    async def get_user_statistics(self, user_id: int, period_days: int = 30) -> dict:
        """Получение статистики пользователя"""
        from datetime import datetime, timedelta

        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)

        records = await self.fuel_record_repository.get_by_user_and_period(
            user_id, start_date, end_date
        )

        total_liters = sum(record.liters.value for record in records)
        unique_cars = len(set(str(record.car_number) for record in records))  # TODO: set comprehension!
        total_refuels = len(records)

        return {
            'total_liters': total_liters,
            'unique_cars': unique_cars,
            'total_refuels': total_refuels,
            'period_days': period_days,
            'average_per_day': total_liters / period_days if period_days > 0 else 0
        }
