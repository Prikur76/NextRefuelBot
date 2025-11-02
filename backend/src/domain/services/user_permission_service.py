# src/domain/services/user_permission_service.py

from ..entities.user_entity import UserEntity
from ..entities.zone_entity import RegionEntity


class UserPermissionService:
    """Сервис для проверки прав доступа пользователей"""

    def __init__(self, superusers: list[int], allowed_user_repository, region_repository):
        self.superusers = superusers
        self.allowed_user_repository = allowed_user_repository
        self.region_repository = region_repository

    async def is_user_allowed(self, telegram_id: int) -> bool:
        """Проверка, разрешен ли пользователь для работы с системой"""
        if self.is_superuser(telegram_id):
            return True
        return await self.allowed_user_repository.is_user_allowed(telegram_id)

    def is_superuser(self, telegram_id: int) -> bool:
        """Проверка, является ли пользователь суперпользователем"""
        return telegram_id in self.superusers

    async def can_add_fuel_record(self, user: UserEntity) -> bool:
        """Проверка прав на добавление заправки"""
        if not user or not user.is_active:
            return False
        return await self.is_user_allowed(user.telegram_id)

    async def can_manage_users(self, user: UserEntity) -> bool:
        """Проверка прав на управление пользователями"""
        if not user:
            return False
        return self.is_superuser(user.telegram_id) or user.is_zonal_admin()

    def can_view_all_reports(self, user: UserEntity) -> bool:
        """Проверка, может ли пользователь просматривать все отчеты"""
        if not user:
            return False
        return user.is_main_admin() or user.is_zonal_admin() or user.is_regional_admin()

    def can_edit_fuel_records(self, user: UserEntity, record_telegram_id: int) -> bool:
        """Проверка, может ли пользователь редактировать запись о заправке"""
        if not user:
            return False
        if user.is_main_admin():
            return True
        return user.telegram_id == record_telegram_id

    def can_access_admin_panel(self, user: UserEntity) -> bool:
        """Проверка, имеет ли пользователь доступ к админ-панели"""
        if not user:
            return False
        return user.is_main_admin() or user.is_zonal_admin() or user.is_regional_admin()

    async def get_accessible_regions(self, user: UserEntity) -> list[RegionEntity]:
        """Получение списка регионов, доступных пользователю"""
        if not user:
            return []

        if user.is_main_admin():
            # Главный администратор видит все регионы
            return await self.region_repository.get_all()

        if user.is_zonal_admin() and user.zone_id:
            # Зональный администратор видит регионы своей зоны
            return await self.region_repository.get_by_zone_id(user.zone_id)

        if user.is_regional_admin() and user.region_id:
            # Региональный администратор видит только свой регион
            region = await self.region_repository.get_by_id(user.region_id)
            return [region] if region else []

        if user.region_id:
            # Обычный сотрудник видит только свой регион
            region = await self.region_repository.get_by_id(user.region_id)
            return [region] if region else []

        # Пользователь без привязки к региону
        return []

    async def get_accessible_region_ids(self, user: UserEntity) -> list[int]:
        """Получение списка ID регионов, доступных пользователю"""
        regions = await self.get_accessible_regions(user)
        return [region.id for region in regions]

    async def can_manage_region(self, user: UserEntity, region_id: int) -> bool:
        """Проверка, может ли пользователь управлять конкретным регионом"""
        if not user:
            return False

        if user.is_main_admin():
            return True

        accessible_regions = await self.get_accessible_region_ids(user)
        return region_id in accessible_regions

    async def can_manage_zone(self, user: UserEntity, zone_id: int) -> bool:
        """Проверка, может ли пользователь управлять конкретной зоной"""
        if not user:
            return False

        if user.is_main_admin():
            return True

        if user.is_zonal_admin() and user.zone_id == zone_id:
            return True

        return False

    async def can_manage_access(self, user: UserEntity) -> bool:
        """Проверка прав на управление доступом пользователей"""
        if not user:
            return False
        return self.is_superuser(user.telegram_id) or user.is_zonal_admin()

    async def is_user_active(self, telegram_id: int) -> bool:
        """Проверка, активен ли пользователь в системе"""
        if self.is_superuser(telegram_id):
            return True
        return await self.allowed_user_repository.is_user_allowed(telegram_id)

    async def get_user_permissions_summary(self, user: UserEntity) -> dict:
        """Получение сводки прав пользователя"""
        if not user:
            return {}

        return {
            'can_add_fuel': await self.can_add_fuel_record(user),
            'can_manage_users': await self.can_manage_users(user),
            'can_view_all_reports': self.can_view_all_reports(user),
            'can_access_admin_panel': self.can_access_admin_panel(user),
            'can_manage_access': await self.can_manage_access(user),
            'is_superuser': self.is_superuser(user.telegram_id),
            'is_active': await self.is_user_active(user.telegram_id)
        }

    def validate_user_role(self, role: str) -> bool:
        """Валидация роли пользователя"""
        valid_roles = ["main", "zonal", "regional", "staff"]
        return role in valid_roles
