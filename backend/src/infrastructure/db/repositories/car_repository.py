# src/infrastructure/db/repositories/car_repository.py

from typing import Optional

from sqlalchemy import select

from .base_repository import BaseRepository
from ..models.car_table import CarTable
from domain.entities.car_entity import CarEntity


class CarRepository(BaseRepository[CarTable, CarEntity]):
    """Репозиторий для работы с автомобилями"""

    def __init__(self, session_factory):
        super().__init__(session_factory, CarTable, CarEntity)

    async def get_by_number(self, state_number: str) -> Optional[CarEntity]:
        """Получение автомобиля по госномеру"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(CarTable).where(CarTable.state_number == state_number.upper())
            )
            car_table = result.scalar_one_or_none()
            return car_table.to_domain() if car_table else None

    async def get_by_code(self, code: str) -> Optional[CarEntity]:
        """Получение автомобиля по коду"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(CarTable).where(CarTable.code == code)
            )
            car_table = result.scalar_one_or_none()
            return car_table.to_domain() if car_table else None

    async def bulk_upsert(self, car_entities: list[CarEntity]) -> dict[str, int]:
        """Массовое обновление/добавление автомобилей"""
        added = 0
        updated = 0

        async with self.session_factory() as session:
            for car_entity in car_entities:
                existing_car = await self.get_by_code(car_entity.code)

                if existing_car:
                    # Обновляем существующий автомобиль
                    car_table = CarTable.from_domain(car_entity)
                    car_table.id = await self._get_table_id_by_code(car_entity.code)

                    await session.merge(car_table)
                    updated += 1
                else:
                    # Добавляем новый автомобиль
                    car_table = CarTable.from_domain(car_entity)
                    session.add(car_table)
                    added += 1

            await session.commit()

        return {"added": added, "updated": updated}

    async def _get_table_id_by_code(self, code: str) -> Optional[int]:
        """Получение ID таблицы по коду автомобиля"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(CarTable.id).where(CarTable.code == code)
            )
            return result.scalar_one_or_none()

    async def get_active_cars(self) -> list[CarEntity]:
        """Получение списка активных автомобилей"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(CarTable).where(CarTable.status == "Active")
            )
            car_tables = result.scalars().all()
            return [car.to_domain() for car in car_tables]
