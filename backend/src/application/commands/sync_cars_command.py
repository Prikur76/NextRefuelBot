# src/application/commands/sync_cars_command.py

from application.dto.car_sync_dto import CarSyncResultDTO
from domain.entities.car_entity import CarEntity
from infrastructure.clients.element_car_client import ElementCarClient
from infrastructure.db.repositories.car_repository import CarRepository


class SyncCarsCommand:
    """Команда для синхронизации автомобилей из внешней системы"""

    def __init__(
        self,
        element_car_client: ElementCarClient,
        car_repository: CarRepository
    ):
        self.element_car_client = element_car_client
        self.car_repository = car_repository

    async def execute(self) -> CarSyncResultDTO:
        """Выполнение синхронизации автомобилей"""

        # Получаем автомобили из внешней системы
        external_cars = await self.element_car_client.fetch_cars()

        if not external_cars:
            return CarSyncResultDTO(added=0, updated=0, errors=0, total=0)

        # Преобразуем в доменные сущности
        car_entities = []
        for external_car in external_cars:
            try:
                car_entity = CarEntity.create_from_external(
                    code=external_car.code,
                    state_number=external_car.state_number,
                    vin=external_car.vin,
                    model=external_car.model,
                    department=external_car.department,
                    region=external_car.region,
                    status=external_car.status
                )
                car_entities.append(car_entity)
            except Exception as e:
                print(f"Ошибка при создании CarEntity: {e}")
                continue

        # Сохраняем в базу данных
        sync_result = await self.car_repository.bulk_upsert(car_entities)

        return CarSyncResultDTO(
            added=sync_result['added'],
            updated=sync_result['updated'],
            errors=len(external_cars) - len(car_entities),
            total=len(external_cars)
        )
