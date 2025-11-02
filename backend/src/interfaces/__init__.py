# src/interfaces/__init__.py

"""
Interfaces module for NextRefuelBot application.

This module contains the external interfaces:
- FastAPI REST API
- Telegram Bot interface
"""

from .api.fastapi_app import app, create_fastapi_app
from .telegram.telegram_bot import start_telegram_bot, stop_telegram_bot, telegram_bot

__all__ = [
    # FastAPI
    'app',
    'create_fastapi_app',

    # Telegram Bot
    'telegram_bot',
    'start_telegram_bot',
    'stop_telegram_bot'
]


__version__ = "1.0.0"
