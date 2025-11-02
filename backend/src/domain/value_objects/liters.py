# src/domain/value_objects/liters.py

from dataclasses import dataclass


@dataclass(frozen=True)
class Liters:
    """Value Object для количества литров топлива"""

    value: float

    def __post_init__(self):
        if self.value <= 0:
            raise ValueError("Liters must be positive")
        max_liters_per_refuel = 100  # Максимальное количество литров в одной заправке
        if self.value > max_liters_per_refuel:
            raise ValueError("Liters value is too large")

        # Округляем до 1 знака после запятой
        object.__setattr__(self, 'value', round(self.value, 1))

    def __str__(self) -> str:
        return f"{self.value:.1f}"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Liters):
            return False
        min_diff = 0.01  # Учет погрешности float
        return abs(self.value - other.value) < min_diff

    def __hash__(self) -> int:
        return hash(self.value)

    def __add__(self, other: 'Liters') -> 'Liters':
        """Сложение литров"""
        return Liters(self.value + other.value)

    def __sub__(self, other: 'Liters') -> 'Liters':
        """Вычитание литров"""
        result = self.value - other.value
        if result <= 0:
            raise ValueError("Result cannot be negative")
        return Liters(result)
