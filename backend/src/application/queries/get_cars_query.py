# src/application/queries/get_cars_query.py

from typing import Optional

from domain.entities.car_entity import CarEntity
from infrastructure.db.repositories.car_repository import CarRepository


class GetCarsQuery:
    """Запрос для получения информации об автомобилях"""

    def __init__(self, car_repository: CarRepository):
        self.car_repository = car_repository

    async def execute(
        self,
        state_number: Optional[str] = None,
        region: Optional[str] = None,
        department: Optional[str] = None,
        status: Optional[str] = None,
        active_only: bool = True
    ) -> list[CarEntity]:
        """Получение списка автомобилей с фильтрацией"""

        cars = await self.car_repository.get_all()

        # Применяем фильтры
        if state_number:
            cars = [c for c in cars if str(c.state_number) == state_number.upper()]

        if region:
            cars = [c for c in cars if c.region == region]

        if department:
            cars = [c for c in cars if c.department == department]

        if status:
            cars = [c for c in cars if c.status == status]

        if active_only:
            cars = [c for c in cars if c.is_active()]

        return cars

    async def get_by_number(self, state_number: str) -> Optional[CarEntity]:
        """Получение автомобиля по госномеру"""
        return await self.car_repository.get_by_number(state_number)

    async def get_available_numbers(self) -> list[str]:
        """Получение списка всех доступных госномеров"""
        cars = await self.car_repository.get_all()
        return [str(car.state_number) for car in cars if car.is_active()]

    async def get_car_statistics(self) -> dict:
        """Получение статистики по автомобилям"""
        cars = await self.car_repository.get_all()

        active_cars = [c for c in cars if c.is_active()]
        inactive_cars = [c for c in cars if not c.is_active()]

        regions = set(c.region for c in cars if c.region)
        departments = set(c.department for c in cars if c.department)

        return {
            'total_cars': len(cars),
            'active_cars': len(active_cars),
            'inactive_cars': len(inactive_cars),
            'unique_regions': len(regions),
            'unique_departments': len(departments),
            'last_sync': max(c.last_sync for c in cars) if cars else None
        }
