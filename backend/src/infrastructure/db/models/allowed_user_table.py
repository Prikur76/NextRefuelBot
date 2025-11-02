# src/infrastructure/db/models/allowed_user_table.py

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String

from .base import Base


class AllowedUserTable(Base):
    """Модель для хранения разрешенных пользователей"""

    __tablename__ = "allowed_users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    full_name = Column(String(150), nullable=True)
    username = Column(String(150), nullable=True)
    department = Column(String(100), nullable=True)
    region = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    added_by = Column(Integer, nullable=True)  # Telegram ID администратора
    added_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    notes = Column(String(500), nullable=True)  # Примечания

    def to_domain(self) -> 'AllowedUserEntity':
        """Преобразование в доменную сущность"""
        from ...domain.entities.allowed_user_entity import AllowedUserEntity
        return AllowedUserEntity(
            telegram_id=self.telegram_id,
            full_name=self.full_name,
            username=self.username,
            department=self.department,
            region=self.region,
            is_active=self.is_active,
            added_by=self.added_by,
            added_at=self.added_at,
            notes=self.notes
        )

    @classmethod
    def from_domain(cls, entity: 'AllowedUserEntity') -> 'AllowedUserTable':
        """Создание из доменной сущности"""
        return cls(
            telegram_id=entity.telegram_id,
            full_name=entity.full_name,
            username=entity.username,
            department=entity.department,
            region=entity.region,
            is_active=entity.is_active,
            added_by=entity.added_by,
            added_at=entity.added_at,
            notes=entity.notes
        )
