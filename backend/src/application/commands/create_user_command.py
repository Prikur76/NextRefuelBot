# src/application/commands/create_user_command.py

from application.dto.user_create_dto import UserCreateDTO
from domain.entities.user_entity import UserEntity
from domain.services.user_permission_service import UserPermissionService
from infrastructure.db.repositories.user_repository import UserRepository


class CreateUserCommand:
    """Команда для создания или обновления пользователя"""

    def __init__(self, user_repository: UserRepository, permission_service: UserPermissionService):
        self.user_repository = user_repository
        self.permission_service = permission_service

    async def execute(self, user_data: UserCreateDTO) -> UserEntity:
        """Создание или обновление пользователя"""

        # Проверяем существующего пользователя
        existing_user = await self.user_repository.get_by_telegram_id(user_data.telegram_id)

        if existing_user:
            # Обновляем существующего пользователя
            return await self._update_existing_user(existing_user, user_data)

        # Создаем нового пользователя
        return await self._create_new_user(user_data)

    async def _create_new_user(self, user_data: UserCreateDTO) -> UserEntity:
        """Создание нового пользователя"""
        # Проверяем, можно ли создать пользователя с ролью 'main'
        if user_data.role == "main":
            existing_main_users = await self.user_repository.get_by_role("main")
            if existing_main_users:
                raise ValueError("Главный администратор уже существует в системе")

        # Создаем сущность пользователя
        if user_data.password:
            # Создаем администратора с паролем
            user_entity = UserEntity.create_admin_user(
                username=user_data.username or "admin",
                full_name=user_data.full_name or "Администратор",
                email=user_data.email or f"{user_data.username}@txnxt.ru",
                password=user_data.password,
                telegram_id=user_data.telegram_id
            )
            user_entity.role = user_data.role
        else:
            # Обычный пользователь из Telegram
            user_entity = UserEntity.create_from_telegram(
                telegram_id=user_data.telegram_id,
                username=user_data.username,
                full_name=user_data.full_name,
                role=user_data.role
            )

        # Устанавливаем дополнительные поля если предоставлены
        if user_data.email:
            user_entity.email = user_data.email
        if user_data.zone_id:
            user_entity.zone_id = user_data.zone_id
        if user_data.region_id:
            user_entity.region_id = user_data.region_id

        # Сохраняем пользователя
        saved_user = await self.user_repository.save(user_entity)
        return saved_user

    async def _update_existing_user(self, existing_user: UserEntity, user_data: UserCreateDTO) -> UserEntity:
        """Обновление существующего пользователя"""
        updates = {}

        if user_data.full_name and existing_user.full_name != user_data.full_name:
            updates['full_name'] = user_data.full_name

        if user_data.role and existing_user.role != user_data.role:
            # Проверяем права на изменение роли
            if not self.permission_service.can_manage_users(existing_user):
                raise PermissionError("Недостаточно прав для изменения роли")
            updates['role'] = user_data.role

        if user_data.email and existing_user.email != user_data.email:
            updates['email'] = user_data.email

        if user_data.zone_id and existing_user.zone_id != user_data.zone_id:
            updates['zone_id'] = user_data.zone_id

        if user_data.region_id and existing_user.region_id != user_data.region_id:
            updates['region_id'] = user_data.region_id

        if updates:
            existing_user.update_profile(**updates)
            await self.user_repository.save(existing_user)
        
        # Обновление пароля
        if user_data.password:
            existing_user.set_password(user_data.password)

        if updates or user_data.password:
            existing_user.update_profile(**updates)
            await self.user_repository.save(existing_user)

        return existing_user
