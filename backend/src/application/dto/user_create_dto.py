# src/application/dto/user_create_dto.py

from dataclasses import dataclass
from typing import Optional


@dataclass
class UserCreateDTO:
    """DTO для создания пользователя"""

    telegram_id: int
    username: Optional[str]
    full_name: Optional[str]
    role: str = "staff"
    email: Optional[str] = None
    zone_id: Optional[int] = None
    region_id: Optional[int] = None

    def __post_init__(self):
        if not self.telegram_id:
            raise ValueError("Telegram ID is required")

        if self.role not in ["main", "zonal", "regional", "staff"]:
            raise ValueError(f"Invalid role: {self.role}")

        if self.email and "@" not in self.email:
            raise ValueError("Invalid email format")

    @classmethod
    def from_telegram_user(cls, telegram_user) -> 'UserCreateDTO':
        """Создание DTO из объекта Telegram пользователя"""
        return cls(
            telegram_id=getattr(telegram_user, "id", None) or telegram_user.get("id"),
            username=getattr(telegram_user, "username", None) or telegram_user.get("username"),
            full_name=getattr(telegram_user, "full_name", None) or telegram_user.get("full_name"),
            role=getattr(telegram_user, "role", None) or "staff"
        )
