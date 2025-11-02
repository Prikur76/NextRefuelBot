# src\core\config/__init__.py

"""
Core module for NextRefuelBot application.

This module contains the fundamental components:
- Configuration management
- Database management
- Dependency injection container
- Task scheduler
"""

from .container import AppContainer, container
from .database import DatabaseManager, db_manager, get_session
from .scheduler import TaskScheduler, scheduler, start_scheduler
from .settings import get_settings, settings

__all__ = [
    # Settings
    'settings',
    'get_settings',

    # Database
    'db_manager',
    'DatabaseManager',
    'get_session',

    # DI Container
    'container',
    'AppContainer',

    # Scheduler
    'scheduler',
    'TaskScheduler',
    'start_scheduler'
]

__version__ = "1.0.0"
__author__ = "NextRefuelBot Team"
