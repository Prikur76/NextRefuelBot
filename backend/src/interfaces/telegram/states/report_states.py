# src/interfaces/telegram/states/report_states.py

from datetime import date
from enum import Enum
from typing import Optional


class ReportStates(Enum):
    """Состояния для процесса формирования отчетов"""

    # Основные состояния выбора типа отчета
    WAITING_REPORT_TYPE = "waiting_report_type"

    # Состояния для отчета по периоду
    WAITING_PERIOD_TYPE = "waiting_period_type"
    WAITING_DATE_FROM = "waiting_date_from"
    WAITING_DATE_TO = "waiting_date_to"

    # Состояния для отчета по автомобилю
    WAITING_CAR_SELECTION = "waiting_car_selection"

    # Состояния для отчета по региону
    WAITING_REGION_SELECTION = "waiting_region_selection"

    # Состояния для детального отчета
    WAITING_DETAILED_FILTERS = "waiting_detailed_filters"

    # Состояния для экспорта
    WAITING_EXPORT_FORMAT = "waiting_export_format"


class ReportType(Enum):
    """Типы доступных отчетов"""

    PERSONAL_STATS = "personal_stats"           # Личная статистика
    PERIOD_REPORT = "period_report"             # Отчет за период
    CAR_REPORT = "car_report"                   # Отчет по автомобилю
    REGIONAL_REPORT = "regional_report"         # Отчет по региону (для админов)
    ZONAL_REPORT = "zonal_report"               # Отчет по зоне (для админов)
    DETAILED_REPORT = "detailed_report"         # Детальный отчет с фильтрами


class PeriodType(Enum):
    """Типы периодов для отчетов"""

    TODAY = "today"
    YESTERDAY = "yesterday"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
    CUSTOM = "custom"  # Произвольный период


class ExportFormat(Enum):
    """Форматы экспорта отчетов"""

    TEXT = "text"           # Текстовый формат в Telegram
    CSV = "csv"             # CSV файл
    EXCEL = "excel"         # Excel файл
    PDF = "pdf"             # PDF документ


class ReportFilters:
    """Класс для хранения фильтров отчета"""
    def __init__(
        self,
        report_type: ReportType,
        period_type: Optional[PeriodType] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        car_number: Optional[str] = None,
        region_id: Optional[int] = None,
        zone_id: Optional[int] = None,
        user_id: Optional[int] = None,
        export_format: ExportFormat = ExportFormat.TEXT
    ):
        self.report_type = report_type
        self.period_type = period_type
        self.date_from = date_from
        self.date_to = date_to
        self.car_number = car_number
        self.region_id = region_id
        self.zone_id = zone_id
        self.user_id = user_id
        self.export_format = export_format

    def is_valid(self) -> bool:
        """Проверка валидности фильтров"""
        report_types = [ReportType.REGIONAL_REPORT, ReportType.ZONAL_REPORT]
        if self.report_type == ReportType.PERIOD_REPORT:
            if self.period_type == PeriodType.CUSTOM:
                return bool(self.date_from and self.date_to and self.date_from <= self.date_to)
            return bool(self.period_type)

        if self.report_type == ReportType.CAR_REPORT:
            return bool(self.car_number)

        if self.report_type in set(report_types):
            return bool(self.region_id or self.zone_id)

        return True

    def get_period_description(self) -> str:
        """Получение текстового описания периода"""
        if self.period_type == PeriodType.TODAY:
            return "за сегодня"

        if self.period_type == PeriodType.YESTERDAY:
            return "за вчера"

        if self.period_type == PeriodType.WEEK:
            return "за неделю"

        if self.period_type == PeriodType.MONTH:
            return "за месяц"

        if self.period_type == PeriodType.QUARTER:
            return "за квартал"

        if self.period_type == PeriodType.YEAR:
            return "за год"

        if self.period_type == PeriodType.CUSTOM and self.date_from and self.date_to:
            return f"с {self.date_from.strftime('%d.%m.%Y')} по {self.date_to.strftime('%d.%m.%Y')}"

        return "за весь период"

    def to_dict(self) -> dict:
        """Преобразование в словарь для хранения в context.user_data"""
        return {
            'report_type': self.report_type.value,
            'period_type': self.period_type.value if self.period_type else None,
            'date_from': self.date_from.isoformat() if self.date_from else None,
            'date_to': self.date_to.isoformat() if self.date_to else None,
            'car_number': self.car_number,
            'region_id': self.region_id,
            'zone_id': self.zone_id,
            'user_id': self.user_id,
            'export_format': self.export_format.value
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ReportFilters':
        """Создание из словаря (из context.user_data)"""
        return cls(
            report_type=ReportType(data['report_type']),
            period_type=PeriodType(data['period_type']) if data['period_type'] else None,
            date_from=date.fromisoformat(data['date_from']) if data['date_from'] else None,
            date_to=date.fromisoformat(data['date_to']) if data['date_to'] else None,
            car_number=data['car_number'],
            region_id=data['region_id'],
            zone_id=data['zone_id'],
            user_id=data['user_id'],
            export_format=ExportFormat(data['export_format']) if data['export_format'] else ExportFormat.TEXT
        )


class ReportContext:
    """Контекст для построения отчета"""

    def __init__(self, user_id: int, user_role: str):
        self.user_id = user_id
        self.user_role = user_role
        self.filters = ReportFilters(ReportType.PERSONAL_STATS)
        self.current_state = ReportStates.WAITING_REPORT_TYPE
        self.step_history = []  # История шагов для кнопки "Назад"

    def set_filters(self, filters: ReportFilters):
        """Установка фильтров отчета"""
        self.filters = filters

    def set_state(self, state: ReportStates):
        """Установка текущего состояния"""
        self.step_history.append(self.current_state)
        self.current_state = state

    def go_back(self) -> bool:
        """Возврат к предыдущему состоянию"""
        if self.step_history:
            self.current_state = self.step_history.pop()
            return True
        return False

    def reset(self):
        """Сброс контекста к начальному состоянию"""
        self.filters = ReportFilters(ReportType.PERSONAL_STATS)
        self.current_state = ReportStates.WAITING_REPORT_TYPE
        self.step_history = []

    def is_admin_report(self) -> bool:
        """Проверка, является ли отчет административным"""
        report_types = [ReportType.REGIONAL_REPORT, ReportType.ZONAL_REPORT, ReportType.DETAILED_REPORT]
        return self.filters.report_type in set(report_types)

    def to_dict(self) -> dict:
        """Сериализация контекста для хранения"""
        return {
            'user_id': self.user_id,
            'user_role': self.user_role,
            'filters': self.filters.to_dict(),
            'current_state': self.current_state.value,
            'step_history': [state.value for state in self.step_history]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ReportContext':
        """Десериализация контекста из словаря"""
        context = cls(data['user_id'], data['user_role'])
        context.filters = ReportFilters.from_dict(data['filters'])
        context.current_state = ReportStates(data['current_state'])
        context.step_history = [ReportStates(state) for state in data['step_history']]
        return context


# Утилиты для работы с отчетами
def get_available_report_types(user_role: str) -> list[ReportType]:
    """Получение доступных типов отчетов в зависимости от роли"""
    base_reports = [
        ReportType.PERSONAL_STATS,
        ReportType.PERIOD_REPORT,
        ReportType.CAR_REPORT
    ]

    superadmin_roles = ["main", "zonal", "regional"]
    if user_role in set(superadmin_roles):
        base_reports.extend([
            ReportType.REGIONAL_REPORT,
            ReportType.DETAILED_REPORT
        ])
    regional_roles = ["main", "regional"]
    if user_role in set(regional_roles):
        base_reports.append(ReportType.ZONAL_REPORT)

    return base_reports


def get_report_type_description(report_type: ReportType) -> str:
    """Получение описания типа отчета"""
    descriptions = {
        ReportType.PERSONAL_STATS: "📊 Личная статистика",
        ReportType.PERIOD_REPORT: "📅 Отчет за период",
        ReportType.CAR_REPORT: "🚗 Отчет по автомобилю",
        ReportType.REGIONAL_REPORT: "🏢 Отчет по региону",
        ReportType.ZONAL_REPORT: "🌍 Отчет по зоне",
        ReportType.DETAILED_REPORT: "🔍 Детальный отчет"
    }
    return descriptions.get(report_type, "Неизвестный отчет")


def get_period_type_description(period_type: PeriodType) -> str:
    """Получение описания типа периода"""
    descriptions = {
        PeriodType.TODAY: "📅 Сегодня",
        PeriodType.YESTERDAY: "📅 Вчера",
        PeriodType.WEEK: "📅 Неделя",
        PeriodType.MONTH: "📅 Месяц",
        PeriodType.QUARTER: "📅 Квартал",
        PeriodType.YEAR: "📅 Год",
        PeriodType.CUSTOM: "📅 Произвольный период"
    }
    return descriptions.get(period_type, "Неизвестный период")


def get_export_format_description(export_format: ExportFormat) -> str:
    """Получение описания формата экспорта"""
    descriptions = {
        ExportFormat.TEXT: "📝 Текст (в Telegram)",
        ExportFormat.CSV: "📊 CSV файл",
        ExportFormat.EXCEL: "📈 Excel файл",
        ExportFormat.PDF: "📄 PDF документ"
    }
    return descriptions.get(export_format, "Неизвестный формат")
