# src/infrastructure/db/models/user_table.py

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .base import Base
from domain.entities.user_entity import UserEntity
from domain.value_objects.user_id import UserId


class UserTable(Base):
    """Модель таблицы пользователей"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(36), unique=True, index=True, nullable=False)  # UUID
    telegram_id = Column(Integer, unique=True, index=True, nullable=True)
    username = Column(String(150), unique=True, index=True, nullable=True)
    full_name = Column(String(150), nullable=True)
    password = Column(String(256), nullable=True)
    role = Column(Enum("main", "zonal", "regional", "staff", name="user_role"),
                  nullable=False, default="staff")
    email = Column(String(120), nullable=True)
    is_active = Column(Boolean, default=True)
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=True)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    zone = relationship("ZoneTable", back_populates="users")
    region = relationship("RegionTable", back_populates="users")
    fuel_records = relationship("FuelRecordTable", back_populates="user", cascade="all, delete-orphan")

    def to_domain(self) -> UserEntity:
        """Преобразование в доменную сущность"""
        return UserEntity(
            user_id=UserId(self.user_id),
            telegram_id=self.telegram_id,
            username=self.username,
            full_name=self.full_name,
            role=self.role,
            email=self.email,
            zone_id=self.zone_id,
            region_id=self.region_id,
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at
        )

    @classmethod
    def from_domain(cls, user_entity: UserEntity) -> 'UserTable':
        """Создание из доменной сущности"""
        return cls(
            user_id=str(user_entity.user_id),
            telegram_id=user_entity.telegram_id,
            username=user_entity.username,
            full_name=user_entity.full_name,
            password=None,  # Пароль устанавливается отдельно
            role=user_entity.role,
            email=user_entity.email,
            is_active=user_entity.is_active,
            zone_id=user_entity.zone_id,
            region_id=user_entity.region_id,
            created_at=user_entity.created_at,
            updated_at=user_entity.updated_at
        )
