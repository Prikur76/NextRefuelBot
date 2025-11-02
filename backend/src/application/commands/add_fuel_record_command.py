# src/application/commands/add_fuel_record_command.py

from application.dto.fuel_record_dto import FuelRecordDTO
from application.events.fuel_record_added_event import FuelRecordAddedEvent
from domain.entities.car_entity import CarEntity
from domain.entities.fuel_record_entity import FuelRecordEntity
from domain.services.fuel_validation_service import FuelValidationService
from infrastructure.clients.google_sheets_client import GoogleSheetsClient
from infrastructure.db.repositories.car_repository import CarRepository
from infrastructure.db.repositories.fuel_record_repository import FuelRecordRepository


class AddFuelRecordCommand:
    """Команда для добавления записи о заправке"""

    def __init__(
        self,
        fuel_record_repository: FuelRecordRepository,
        car_repository: CarRepository,
        google_sheets_client: GoogleSheetsClient,
        validation_service: FuelValidationService
    ):
        self.fuel_record_repository = fuel_record_repository
        self.car_repository = car_repository
        self.google_sheets_client = google_sheets_client
        self.validation_service = validation_service

    async def execute(self, fuel_data: FuelRecordDTO) -> FuelRecordEntity:
        """Добавление записи о заправке"""

        # Получаем автомобиль
        car = await self.car_repository.get_by_number(str(fuel_data.car_number))
        if not car:
            raise ValueError(f"Автомобиль с номером {fuel_data.car_number} не найден")

        # Получаем предыдущие записи пользователя для валидации
        user_records = await self.fuel_record_repository.get_by_user(fuel_data.telegram_id)

        # Валидируем заправку
        is_valid, message = self.validation_service.validate_comprehensive(
            liters=fuel_data.liters,
            car=car,
            user_records=user_records,
            new_record_timestamp=fuel_data.timestamp
        )

        if not is_valid:
            raise ValueError(f"Ошибка валидации: {message}")

        # Создаем сущность записи
        fuel_record = FuelRecordEntity.create(
            telegram_id=fuel_data.telegram_id,
            car_number=str(fuel_data.car_number),
            liters=fuel_data.liters.value,
            timestamp=fuel_data.timestamp
        )

        # Сохраняем в базу данных
        saved_record = await self.fuel_record_repository.save(fuel_record)

        try:
            # Отправляем в Google Sheets
            await self._send_to_google_sheets(saved_record, car)
        except Exception as e:
            # Логируем ошибку, но не прерываем выполнение
            print(f"Ошибка при отправке в Google Sheets: {e}")

        # Создаем событие
        event = FuelRecordAddedEvent(
            record_id=saved_record.id,
            telegram_id=saved_record.telegram_id,
            car_number=saved_record.car_number,
            liters=saved_record.liters,
            timestamp=saved_record.timestamp
        )

        # Здесь можно добавить обработку события (например, отправка уведомлений)
        await self._handle_fuel_record_added_event(event)

        return saved_record

    async def _send_to_google_sheets(self, record: FuelRecordEntity, car: CarEntity) -> None:
        """Отправка данных в Google Sheets"""
        row_data = [
            record.timestamp.isoformat(),
            record.telegram_id,
            str(record.car_number),
            float(record.liters.value),
            car.model or "",
            car.department or "",
            car.region or ""
        ]

        await self.google_sheets_client.append_row("fuel_records", row_data)

    async def _handle_fuel_record_added_event(self, event: FuelRecordAddedEvent) -> None:
        """Обработка события добавления записи о заправке"""
        # Здесь можно добавить логику отправки уведомлений,
        # обновления статистики и т.д.
        print(f"Запись о заправке добавлена: {event.record_id}")
