# src/infrastructure/clients/element_car_client.py

import asyncio
import json
from datetime import datetime
from typing import Any, Optional

import aiohttp

from application.dto.car_sync_dto import CarSyncDTO
from core.config.settings import settings


class ElementCarClient:
    """Клиент для работы с API 1С:Элемент"""

    def __init__(
        self,
        car_url: str = None,
        auth_user: str = None,
        auth_password: str = None
    ):
        self.car_url = car_url or settings.element.car_url
        self.auth_user = auth_user or settings.element.auth_user
        self.auth_password = auth_password or settings.element.auth_password.get_secret_value()
        self.last_checked = None

        if not self.car_url or not self.auth_user or not self.auth_password:
            raise RuntimeError("Element API: не заданы URL, пользователь или пароль")

        self.headers = {
            "Content-Type": "application/json",
        }

    async def fetch_cars(self) -> list[CarSyncDTO]:
        """
        Запрашивает список автомобилей из 1С:Элемент.
        """
        auth = aiohttp.BasicAuth(self.auth_user, self.auth_password)

        try:
            async with aiohttp.ClientSession() as session:
                self.last_checked = datetime.now()

                async with session.get(self.car_url, auth=auth, timeout=15) as resp:
                    if resp.status != 200:
                        raise RuntimeError(f"API returned status {resp.status}")

                    text = await resp.text()
                    data = json.loads(text)

                    # Обработка разных форматов ответа
                    if isinstance(data, list):
                        items = data
                    elif isinstance(data, dict) and "items" in data:
                        items = data["items"]
                    else:
                        items = []

                    # Преобразуем в DTO
                    car_dtos = []
                    for item in items:
                        if not isinstance(item, dict):
                            continue

                        try:
                            car_dto = CarSyncDTO(
                                code=str(item.get("Code", "")),
                                state_number=item.get("Number", "").strip(),
                                vin=item.get("VIN"),
                                model=item.get("Model"),
                                department=item.get("Department"),
                                region=item.get("Region"),
                                status="Active" if item.get("Activity", True) else "Inactive"
                            )
                            car_dtos.append(car_dto)
                        except Exception as e:
                            print(f"Ошибка при создании CarSyncDTO: {e}")
                            continue

                    return car_dtos

        except asyncio.TimeoutError:
            raise RuntimeError("Таймаут при подключении к 1С:Элемент")
        except aiohttp.ClientError as e:
            raise RuntimeError(f"Ошибка сети: {e}")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Ошибка парсинга JSON: {e}")
        except Exception as e:
            raise RuntimeError(f"Неожиданная ошибка: {e}")

    async def check_availability(self) -> bool:
        """Проверка доступности API"""
        try:
            auth = aiohttp.BasicAuth(self.auth_user, self.auth_password)
            async with aiohttp.ClientSession() as session:
                async with session.get(self.car_url, auth=auth, timeout=5) as resp:
                    return resp.status == 200
        except:
            return False

    async def get_sample_data(self, limit: int = 5) -> list[dict[str, Any]]:
        """Получение примеров данных для проверки"""
        try:
            cars = await self.fetch_cars()
            sample = cars[:limit]
            return [
                {
                    "code": car.code,
                    "state_number": car.state_number,
                    "model": car.model,
                    "department": car.department
                }
                for car in sample
            ]
        except:
            return []

    def get_last_checked_time(self) -> Optional[datetime]:
        """Получение времени последней проверки"""
        return self.last_checked
