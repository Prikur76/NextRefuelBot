# src/core/config/container.py

from dependency_injector import containers, providers

from .database import DatabaseManager, db_manager
from .settings import settings

from application.commands.add_fuel_record_command import AddFuelRecordCommand
from application.commands.create_user_command import CreateUserCommand
from application.commands.manage_access_commands import AddUserToWhitelistCommand, RemoveUserFromWhitelistCommand
from application.commands.sync_cars_command import SyncCarsCommand
from application.queries.get_cars_query import GetCarsQuery
from application.queries.get_user_records_query import GetUserRecordsQuery
from application.queries.get_whitelist_stats_query import GetWhitelistStatsQuery
from application.queries.list_allowed_users_query import ListAllowedUsersQuery
from application.queries.region_queries import (
    GetAllZonesWithRegionsQuery,
    GetRegionsByZoneQuery,
    GetUserAccessibleRegionsQuery,
)
from application.queries.sync_cars_query import SyncCarsQuery
from domain.services.fuel_validation_service import FuelValidationService
from domain.services.user_permission_service import UserPermissionService
from infrastructure.clients.element_car_client import ElementCarClient
from infrastructure.clients.google_sheets_client import GoogleSheetsClient
from infrastructure.db.repositories.allowed_user_repository import AllowedUserRepository
from infrastructure.db.repositories.car_repository import CarRepository
from infrastructure.db.repositories.fuel_record_repository import FuelRecordRepository
from infrastructure.db.repositories.region_repository import RegionRepository
from infrastructure.db.repositories.user_repository import UserRepository
from infrastructure.db.repositories.zone_repository import ZoneRepository
from infrastructure.messaging.telegram_bot_client import TelegramBotClient


class CoreContainer(containers.DeclarativeContainer):
    """Контейнер для основных компонентов"""

    config = providers.Configuration()
    config.from_pydantic(settings)

    # Database
    database_manager = providers.Singleton(DatabaseManager)
    session_factory = providers.Factory(
        lambda: db_manager.session_factory
    )


class RepositoryContainer(containers.DeclarativeContainer):
    """Контейнер для репозиториев"""

    user_repository = providers.Factory(
        UserRepository,
        session_factory=CoreContainer.session_factory
    )

    allowed_user_repository = providers.Factory(
        AllowedUserRepository,
        session_factory=CoreContainer.session_factory
    )

    car_repository = providers.Factory(
        CarRepository,
        session_factory=CoreContainer.session_factory
    )

    fuel_record_repository = providers.Factory(
        FuelRecordRepository,
        session_factory=CoreContainer.session_factory
    )

    zone_repository = providers.Factory(
        ZoneRepository,
        session_factory=CoreContainer.session_factory
    )

    region_repository = providers.Factory(
        RegionRepository,
        session_factory=CoreContainer.session_factory
    )


class ServiceContainer(containers.DeclarativeContainer):
    """Контейнер для доменных сервисов"""

    user_permission_service = providers.Factory(
        UserPermissionService,
        superusers=settings.get_superusers(),
        allowed_user_repository=RepositoryContainer.allowed_user_repository,
        region_repository=RepositoryContainer.region_repository
    )

    fuel_validation_service = providers.Factory(
        FuelValidationService,
        max_liters_per_refuel=200.0,
        min_refuel_interval=5
    )


class ClientContainer(containers.DeclarativeContainer):
    """Контейнер для внешних клиентов"""

    element_car_client = providers.Singleton(
        ElementCarClient,
        car_url=settings.element.car_url,
        auth_user=settings.element.auth_user,
        auth_password=settings.element.auth_password.get_secret_value()
    )

    google_sheets_client = providers.Singleton(
        GoogleSheetsClient,
        spreadsheet_id=settings.gsheet.spreadsheet_id
    )

    telegram_bot_client = providers.Singleton(
        TelegramBotClient,
        token=settings.bot.token.get_secret_value()
    )


class CommandContainer(containers.DeclarativeContainer):
    """Контейнер для команд"""

    create_user_command = providers.Factory(
        CreateUserCommand,
        user_repository=RepositoryContainer.user_repository,
        permission_service=ServiceContainer.user_permission_service
    )

    add_user_to_whitelist_command = providers.Factory(
        AddUserToWhitelistCommand,
        allowed_user_repository=RepositoryContainer.allowed_user_repository
    )

    remove_user_from_whitelist_command = providers.Factory(
        RemoveUserFromWhitelistCommand,
        allowed_user_repository=RepositoryContainer.allowed_user_repository
    )

    add_fuel_record_command = providers.Factory(
        AddFuelRecordCommand,
        fuel_record_repository=RepositoryContainer.fuel_record_repository,
        car_repository=RepositoryContainer.car_repository,
        google_sheets_client=ClientContainer.google_sheets_client,
        validation_service=ServiceContainer.fuel_validation_service
    )

    sync_cars_command = providers.Factory(
        SyncCarsCommand,
        element_car_client=ClientContainer.element_car_client,
        car_repository=RepositoryContainer.car_repository
    )


class QueryContainer(containers.DeclarativeContainer):
    """Контейнер для запросов"""

    get_user_records_query = providers.Factory(
        GetUserRecordsQuery,
        fuel_record_repository=RepositoryContainer.fuel_record_repository
    )

    get_whitelist_stats_query = providers.Factory(
        GetWhitelistStatsQuery,
        allowed_user_repository=RepositoryContainer.allowed_user_repository
    )

    list_allowed_users_query = providers.Factory(
        ListAllowedUsersQuery,
        allowed_user_repository=RepositoryContainer.allowed_user_repository
    )

    get_cars_query = providers.Factory(
        GetCarsQuery,
        car_repository=RepositoryContainer.car_repository
    )

    sync_cars_query = providers.Factory(
        SyncCarsQuery,
        element_car_client=ClientContainer.element_car_client
    )

    get_user_accessible_regions_query = providers.Factory(
        GetUserAccessibleRegionsQuery,
        permission_service=ServiceContainer.user_permission_service
    )

    get_regions_by_zone_query = providers.Factory(
        GetRegionsByZoneQuery,
        region_repository=RepositoryContainer.region_repository
    )

    get_all_zones_with_regions_query = providers.Factory(
        GetAllZonesWithRegionsQuery,
        zone_repository=RepositoryContainer.zone_repository
    )


class AppContainer(containers.DeclarativeContainer):
    """Главный контейнер приложения"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            # Модули, которые будут использовать DI
            "interfaces.api.routes.user_routes",
            "interfaces.api.routes.fuel_routes",
            "interfaces.api.routes.car_routes",
            "interfaces.telegram.handlers.start_handler",
            "interfaces.telegram.handlers.fuel_input_handler",
        ]
    )

    # Включаем все подконтейнеры
    core = providers.Container(CoreContainer)
    services = providers.Container(ServiceContainer)
    repositories = providers.Container(RepositoryContainer)
    clients = providers.Container(ClientContainer)
    commands = providers.Container(CommandContainer)
    queries = providers.Container(QueryContainer)


# Глобальный контейнер (инициализация при первом обращении)
container: AppContainer | None = None


def get_container() -> AppContainer:
    global container
    if container is None:
        container = AppContainer()
    return container
