# src/interfaces/telegram/states/fuel_states.py

from enum import Enum


class FuelStates(Enum):
    """Состояния для процесса ввода заправки"""

    WAITING_CAR = 1
    WAITING_LITERS = 2
    WAITING_CONFIRMATION = 3
    WAITING_PHOTO = 4  # Для будущего расширения - фото чека


class ReportStates(Enum):
    """Состояния для процесса формирования отчетов"""

    WAITING_PERIOD = 1
    WAITING_DATE_FROM = 2
    WAITING_DATE_TO = 3
    WAITING_CAR_SELECTION = 4


class AdminStates(Enum):
    """Состояния для админ-панели"""

    WAITING_USER_ACTION = 1
    WAITING_CAR_ACTION = 2
    WAITING_SYNC_CONFIRMATION = 3
