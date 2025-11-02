# src/domain/value_objects/user_id.py

import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class UserId:
    """Value Object для идентификатора пользователя"""

    value: str

    def __init__(self, value: str = None):
        if value is None:
            object.__setattr__(self, 'value', str(uuid.uuid4()))
        else:
            if not self._is_valid_uuid(value):
                raise ValueError(f"Invalid UUID: {value}")
            object.__setattr__(self, 'value', value)

    def _is_valid_uuid(self, uuid_string: str) -> bool:
        """Проверка валидности UUID"""
        try:
            uuid.UUID(uuid_string)
            return True
        except ValueError:
            return False

    def __str__(self) -> str:
        return self.value

    def __eq__(self, other) -> bool:
        if not isinstance(other, UserId):
            return False
        return self.value == other.value

    def __hash__(self) -> int:
        return hash(self.value)
