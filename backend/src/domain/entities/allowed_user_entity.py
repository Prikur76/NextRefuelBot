# src/domain/entities/allowed_user_entity.py

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class AllowedUserEntity:
    """Сущность разрешенного пользователя"""

    telegram_id: int
    full_name: Optional[str] = None
    username: Optional[str] = None
    department: Optional[str] = None
    region: Optional[str] = None
    is_active: bool = True
    added_by: Optional[int] = None
    added_at: Optional[datetime] = None
    notes: Optional[str] = None

    def deactivate(self) -> None:
        """Деактивация пользователя"""
        self.is_active = False

    def activate(self) -> None:
        """Активация пользователя"""
        self.is_active = True

    def update_info(
        self,
        full_name: Optional[str] = None,
        department: Optional[str] = None,
        region: Optional[str] = None,
        notes: Optional[str] = None
    ) -> None:
        """Обновление информации о пользователе"""
        if full_name is not None:
            self.full_name = full_name
        if department is not None:
            self.department = department
        if region is not None:
            self.region = region
        if notes is not None:
            self.notes = notes
