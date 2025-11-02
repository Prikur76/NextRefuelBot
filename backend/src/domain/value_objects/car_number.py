# src/domain/value_objects/car_number.py

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class CarNumber:
    """Value Object для госномера автомобиля"""

    value: str

    def __post_init__(self):
        if not self._is_valid():
            raise ValueError(f"Invalid car number format: {self.value}")
        # Нормализуем значение (убираем пробелы, приводим к верхнему регистру)
        object.__setattr__(self, 'value', self.value.upper().replace(' ', ''))

    def _is_valid(self) -> bool:
        """Проверка валидности госномера"""
        min_length = 7
        if not self.value or len(self.value) < min_length:
            return False

        # Базовые паттерны для российских госномеров
        patterns = [
            r'^[А-Я]{1}\d{3}[А-Я]{2}\d{2,3}$',  # Стандартный: А123БВ77
            r'^[А-Я]{2}\d{3}\d{2,3}$'           # Другой формат: АБ12377
        ]

        return any(re.match(pattern, self.value.upper()) for pattern in patterns)

    def __str__(self) -> str:
        return self.value

    def __eq__(self, other) -> bool:
        if not isinstance(other, CarNumber):
            return False
        return self.value == other.value

    def __hash__(self) -> int:
        return hash(self.value)

    def get_formatted(self) -> str:
        """Получение отформатированного номера"""
        return f"{self.value}"
