# src/domain/entities/user_entity.py

import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from domain.value_objects.user_id import UserId


@dataclass
class UserEntity:
    """Сущность пользователя системы"""

    user_id: UserId
    telegram_id: int
    username: Optional[str]
    full_name: Optional[str]
    role: str
    email: Optional[str]
    zone_id: Optional[int]
    region_id: Optional[int]
    is_active: bool = True
    _hashed_password: Optional[str] = field(default=None, repr=False)
    created_at: datetime
    updated_at: datetime

    def __post_init__(self):
        if not self.telegram_id:
            raise ValueError("Telegram ID is required")

        roles = ["main", "zonal", "regional", "staff"]
        if self.role not in roles:
            raise ValueError(f"Invalid role: {self.role}")

    @classmethod
    def create_from_telegram(
        cls,
        telegram_id: int,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
        role: str = "staff"
    ) -> 'UserEntity':
        """Создание пользователя из данных Telegram"""
        now = datetime.now()
        return cls(
            user_id=UserId(),
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            role=role,
            email=None,
            zone_id=None,
            region_id=None,
            is_active=True,
            created_at=now,
            updated_at=now
        )

    @classmethod
    def create_admin_user(
        cls,
        username: str,
        full_name: str,
        email: str,
        password: str,
        telegram_id: int = 000000000
    ) -> "UserEntity":
        """Создание администратора с паролем"""
        user = cls(
            telegram_id=UserId(telegram_id),
            username=username,
            full_name=full_name,
            role="main",
            email=email,
            is_active=True
        )
        user.set_password(password)
        return user

    def set_password(self, password: str):
        """Установка хешированного пароля"""
        self._hashed_password = hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password: str) -> bool:
        """Проверка пароля"""
        if not self._hashed_password:
            return False
        return self._hashed_password == hashlib.sha256(password.encode()).hexdigest()

    @property
    def hashed_password(self) -> Optional[str]:
        return self._hashed_password

    def update_profile(
        self,
        full_name: Optional[str] = None,
        role: Optional[str] = None,
        email: Optional[str] = None,
        zone_id: Optional[int] = None,
        region_id: Optional[int] = None
    ) -> None:
        """Обновление профиля пользователя"""
        if full_name is not None:
            self.full_name = full_name
        if role is not None:
            roles = ["main", "zonal", "regional", "staff"]
            if role not in roles:
                raise ValueError(f"Invalid role: {role}")
            self.role = role
        if email is not None:
            self.email = email
        if zone_id is not None:
            self.zone_id = zone_id
        if region_id is not None:
            self.region_id = region_id

        self.updated_at = datetime.now()

    def deactivate(self) -> None:
        """Деактивация пользователя"""
        self.is_active = False
        self.updated_at = datetime.now()

    def activate(self) -> None:
        """Активация пользователя"""
        self.is_active = True
        self.updated_at = datetime.now()

    def is_main_admin(self) -> bool:
        """Проверка, является ли пользователь главным администратором"""
        return self.role == "main"

    def is_zonal_admin(self) -> bool:
        """Проверка, является ли пользователь зональным администратором"""
        return self.role == "zonal"

    def is_regional_admin(self) -> bool:
        """Проверка, является ли пользователь региональным администратором"""
        return self.role == "regional"

    def is_staff(self) -> bool:
        """Проверка, является ли пользователь сотрудником"""
        return self.role == "staff"

    def to_dict(self):
        """Преобразование в словарь (без пароля)"""
        return {
            "telegram_id": int(self.telegram_id),
            "username": self.username,
            "full_name": self.full_name,
            "role": self.role,
            "email": self.email,
            "zone_id": self.zone_id,
            "region_id": self.region_id,
            "is_active": self.is_active
        }
