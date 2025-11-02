# src/interfaces/api/routes/car_routes.py

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from application.queries.get_cars_query import GetCarsQuery
from core.config.container import get_container

container = get_container()

router = APIRouter(prefix="/cars", tags=["cars"])


class CarResponse(BaseModel):
    code: str
    state_number: str
    vin: Optional[str]
    model: Optional[str]
    department: Optional[str]
    region: Optional[str]
    status: str
    last_sync: str

    class Config:
        from_attributes = True


class CarStatisticsResponse(BaseModel):
    total_cars: int
    active_cars: int
    inactive_cars: int
    unique_regions: int
    unique_departments: int
    last_sync: Optional[str]


@router.get("/", response_model=list[CarResponse])
async def list_cars(
    state_number: Optional[str] = None,
    region: Optional[str] = None,
    department: Optional[str] = None,
    status: Optional[str] = None,
    active_only: bool = True
):
    """Получение списка автомобилей"""
    query: GetCarsQuery = container.queries.get_cars_query()

    try:
        cars = await query.execute(
            state_number=state_number,
            region=region,
            department=department,
            status=status,
            active_only=active_only
        )

        return [
            CarResponse(
                code=car.code,
                state_number=str(car.state_number),
                vin=car.vin,
                model=car.model,
                department=car.department,
                region=car.region,
                status=car.status,
                last_sync=car.last_sync.isoformat()
            )
            for car in cars
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/{state_number}", response_model=CarResponse)
async def get_car(state_number: str):
    """Получение автомобиля по госномеру"""
    query: GetCarsQuery = container.queries.get_cars_query()

    car = await query.get_by_number(state_number)
    if not car:
        raise HTTPException(status_code=404, detail="Автомобиль не найден")

    return CarResponse(
        code=car.code,
        state_number=str(car.state_number),
        vin=car.vin,
        model=car.model,
        department=car.department,
        region=car.region,
        status=car.status,
        last_sync=car.last_sync.isoformat()
    )


@router.get("/statistics/summary", response_model=CarStatisticsResponse)
async def get_car_statistics():
    """Получение статистики по автомобилям"""
    query: GetCarsQuery = container.queries.get_cars_query()

    try:
        stats = await query.get_car_statistics()

        return CarStatisticsResponse(
            total_cars=stats['total_cars'],
            active_cars=stats['active_cars'],
            inactive_cars=stats['inactive_cars'],
            unique_regions=stats['unique_regions'],
            unique_departments=stats['unique_departments'],
            last_sync=stats['last_sync'].isoformat() if stats['last_sync'] else None
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера: " + str(e))


@router.get("/available/numbers", response_model=list[str])
async def get_available_car_numbers():
    """Получение списка доступных госномеров"""
    query: GetCarsQuery = container.queries.get_cars_query()

    try:
        numbers = await query.get_available_numbers()
        return numbers

    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера: " + str(e))
