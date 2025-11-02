# src/core/config/settings.py

from functools import lru_cache
from pathlib import Path as PathLib
from pydantic import PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = PathLib(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
ENV_DIR = PathLib(__file__).parent.parent.parent.parent


class DatabaseSettings(BaseSettings):
    """Настройки базы данных"""

    url: str = "sqlite+aiosqlite:///./app.db"
    echo: bool = False

    model_config = SettingsConfigDict(
        env_prefix="database_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )


class TelegramBotSettings(BaseSettings):
    """Настройки Telegram бота"""

    token: SecretStr
    superusers: str = ""  # Список через запятую

    model_config = SettingsConfigDict(
        env_prefix="bot_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )

    def superusers_list(self) -> list[int]:
        """Преобразование строки суперпользователей в список"""
        if not self.superusers:
            return []
        return [int(tid.strip()) for tid in self.superusers.split(",") if tid.strip()]


class APISettings(BaseSettings):
    """Настройки API"""

    port: PositiveInt = 8000
    host: str = "127.0.0.1"
    jwt_secret: SecretStr
    api_key: SecretStr
    algorithm: str = "HS256"

    model_config = SettingsConfigDict(
        env_prefix="api_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )


class GoogleSheetsSettings(BaseSettings):
    """Настройки Google Sheets"""

    credentials_json_path: str
    spreadsheet_id: str
    sheet_name: str = "fuel_records"

    model_config = SettingsConfigDict(
        env_prefix="gsheet_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )


class ElementSettings(BaseSettings):
    """Настройки 1С:Элемент"""

    car_url: str
    auth_user: str
    auth_password: SecretStr

    model_config = SettingsConfigDict(
        env_prefix="element_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )


class LogSettings(BaseSettings):
    """Настройки логирования"""

    level: str = "INFO"
    file: str = "logs/app.log"
    rotation: str = "500 MB"
    retention: str = "10 days"

    model_config = SettingsConfigDict(
        env_prefix="log_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )


class AppSettings(BaseSettings):
    """Основные настройки приложения"""

    # Название приложения
    name: str = "NextRefuelBot"
    version: str = "1.0.0"
    debug: bool = False

    # Компоненты
    database: DatabaseSettings
    bot: TelegramBotSettings
    api: APISettings
    gsheet: GoogleSheetsSettings
    element: ElementSettings
    log: LogSettings

    model_config = SettingsConfigDict(
        env_file=ENV_DIR / ".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore"
    )

    def get_database_url(self) -> str:
        """Получение URL базы данных"""
        return self.database.url

    def get_superusers(self) -> list[int]:
        """Получение списка суперпользователей"""
        return self.bot.superusers_list()

    def is_superuser(self, telegram_id: int) -> bool:
        """Проверка, является ли пользователь суперпользователем"""
        return telegram_id in self.get_superusers()


@lru_cache
def get_settings() -> AppSettings:
    """Получение настроек приложения (с кэшированием)"""
    return AppSettings()


# Глобальный экземпляр настроек
settings = get_settings()

# print(settings.model_dump_json(indent=4))
