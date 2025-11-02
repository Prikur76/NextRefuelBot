# src/infrastructure/db/repositories/fuel_record_repository.py

from datetime import datetime

from sqlalchemy import and_, select

from .base_repository import BaseRepository
from ..models.fuel_record_table import FuelRecordTable
from ..models.user_table import UserTable
from domain.entities.fuel_record_entity import FuelRecordEntity


class FuelRecordRepository(BaseRepository[FuelRecordTable, FuelRecordEntity]):
    """Репозиторий для работы с записями о заправках"""

    def __init__(self, session_factory):
        super().__init__(session_factory, FuelRecordTable, FuelRecordEntity)

    async def get_by_user(self, telegram_id: int) -> list[FuelRecordEntity]:
        """Получение записей по Telegram ID пользователя"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(FuelRecordTable)
                .join(UserTable)
                .where(UserTable.telegram_id == telegram_id)
            )
            record_tables = result.scalars().all()
            return [record.to_domain() for record in record_tables]

    async def get_by_user_and_period(
        self,
        telegram_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> list[FuelRecordEntity]:
        """Получение записей пользователя за период"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(FuelRecordTable)
                .join(UserTable)
                .where(
                    and_(
                        UserTable.telegram_id == telegram_id,
                        FuelRecordTable.dt >= start_date,
                        FuelRecordTable.dt <= end_date
                    )
                )
            )
            record_tables = result.scalars().all()
            return [record.to_domain() for record in record_tables]

    async def save(self, fuel_entity: FuelRecordEntity) -> FuelRecordEntity:
        """Сохранение записи о заправке"""
        async with self.session_factory() as session:
            # Получаем user_id по telegram_id
            user_result = await session.execute(
                select(UserTable.id).where(UserTable.telegram_id == fuel_entity.telegram_id)
            )
            user_id = user_result.scalar_one_or_none()

            if not user_id:
                raise ValueError(f"User with telegram_id {fuel_entity.telegram_id} not found")

            fuel_table = FuelRecordTable.from_domain(fuel_entity, user_id)
            session.add(fuel_table)
            await session.commit()
            await session.refresh(fuel_table)

            # Возвращаем полную доменную сущность
            return fuel_table.to_domain()

    async def get_by_car_number(self, car_number: str) -> list[FuelRecordEntity]:
        """Получение записей по номеру автомобиля"""
        async with self.session_factory() as session:
            result = await session.execute(
                select(FuelRecordTable).where(FuelRecordTable.car_number == car_number.upper())
            )
            record_tables = result.scalars().all()
            return [record.to_domain() for record in record_tables]
