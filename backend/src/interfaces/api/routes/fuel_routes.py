# src/interfaces/api/routes/fuel_routes.py

from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from application.commands.add_fuel_record_command import AddFuelRecordCommand
from application.dto.fuel_record_dto import FuelRecordDTO
from application.queries.get_user_records_query import GetUserRecordsQuery
from core.config.container import get_container

container = get_container()

router = APIRouter(prefix="/fuel", tags=["fuel"])


class FuelRecordCreateRequest(BaseModel):
    car_number: str = Field(..., min_length=3, max_length=16, description="Госномер автомобиля")
    liters: float = Field(..., gt=0, le=200, description="Количество литров")
    timestamp: Optional[datetime] = None


class FuelRecordResponse(BaseModel):
    id: int
    telegram_id: int
    car_number: str
    liters: float
    timestamp: str
    created_at: str

    class Config:
        from_attributes = True


class FuelStatisticsResponse(BaseModel):
    total_liters: float
    total_refuels: int
    unique_cars: int
    period_days: int
    average_per_day: float


@router.post("/", response_model=FuelRecordResponse, status_code=status.HTTP_201_CREATED)
async def add_fuel_record(
    record_data: FuelRecordCreateRequest,
    telegram_id: int = Query(..., description="Telegram ID пользователя")
):
    """Добавление записи о заправке"""
    command: AddFuelRecordCommand = container.commands.add_fuel_record_command()

    try:
        fuel_dto = FuelRecordDTO.from_user_input(
            telegram_id=telegram_id,
            car_number=record_data.car_number,
            liters=record_data.liters,
            timestamp=record_data.timestamp
        )

        record = await command.execute(fuel_dto)

        return FuelRecordResponse(
            id=record.id,
            telegram_id=record.telegram_id,
            car_number=str(record.car_number),
            liters=float(record.liters.value),
            timestamp=record.timestamp.isoformat(),
            created_at=datetime.now().isoformat()
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера: " + str(e))


@router.get("/history", response_model=list[FuelRecordResponse])
async def get_fuel_history(
    telegram_id: int = Query(..., description="Telegram ID пользователя"),
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    car_number: Optional[str] = None,
    limit: int = Query(100, le=1000),
    offset: int = 0
):
    """Получение истории заправок"""
    query: GetUserRecordsQuery = container.queries.get_user_records_query()

    try:
        records = await query.execute(
            user_id=telegram_id,
            date_from=date_from,
            date_to=date_to,
            car_number=car_number,
            limit=limit,
            offset=offset
        )

        return [
            FuelRecordResponse(
                id=record.id,
                telegram_id=record.telegram_id,
                car_number=str(record.car_number),
                liters=float(record.liters.value),
                timestamp=record.timestamp.isoformat(),
                created_at=record.timestamp.isoformat()
            )
            for record in records
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера: " + str(e))


@router.get("/statistics", response_model=FuelStatisticsResponse)
async def get_fuel_statistics(
    telegram_id: int = Query(..., description="Telegram ID пользователя"),
    period_days: int = Query(30, le=365, description="Период в днях")
):
    """Получение статистики по заправкам"""
    query: GetUserRecordsQuery = container.queries.get_user_records_query()

    try:
        stats = await query.get_user_statistics(telegram_id, period_days)

        return FuelStatisticsResponse(**stats)

    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера: " + str(e))


@router.get("/records/{record_id}", response_model=FuelRecordResponse)
async def get_fuel_record(record_id: int):
    """Получение конкретной записи о заправке"""
    fuel_repo = container.repositories.fuel_record_repository()
    record = await fuel_repo.get_by_id(record_id)

    if not record:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    return FuelRecordResponse(
        id=record.id,
        telegram_id=record.telegram_id,
        car_number=str(record.car_number),
        liters=float(record.liters.value),
        timestamp=record.timestamp.isoformat(),
        created_at=record.timestamp.isoformat()
    )
