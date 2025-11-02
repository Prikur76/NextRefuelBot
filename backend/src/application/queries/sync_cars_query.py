# src/application/queries/sync_cars_query.py

from typing import Any

from infrastructure.clients.element_car_client import ElementCarClient


class SyncCarsQuery:
    """Запрос для проверки статуса синхронизации автомобилей"""

    def __init__(self, element_car_client: ElementCarClient):
        self.element_car_client = element_car_client

    async def execute(self) -> dict[str, Any]:
        """Проверка доступности внешнего API и получение базовой информации"""

        try:
            # Проверяем доступность API
            is_available = await self.element_car_client.check_availability()

            if not is_available:
                return {
                    'status': 'unavailable',
                    'message': 'Внешний API недоступен'
                }

            # Получаем базовую информацию о данных
            sample_data = await self.element_car_client.get_sample_data(limit=5)

            return {
                'status': 'available',
                'sample_count': len(sample_data),
                'sample_data': sample_data,
                'last_checked': self.element_car_client.get_last_checked_time()
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'last_checked': self.element_car_client.get_last_checked_time()
            }
