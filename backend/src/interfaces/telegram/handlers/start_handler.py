# src/interfaces/telegram/handlers/start_handler.py

from loguru import logger
from telegram import ReplyKeyboardRemove, Update
from telegram.ext import ContextTypes

from ..keyboards.main_keyboard import MainKeyboard
from application.dto.user_create_dto import UserCreateDTO
from core.config.settings import settings
from core.config.container import get_container


container = get_container()


class StartHandler:
    """Обработчик команды /start"""

    def __init__(self):
        self.keyboard = MainKeyboard()

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        try:
            user = update.effective_user

            logger.info(f"👤 Пользователь {user.id} запустил бота")

            permission_service = container.services.user_permission_service()
            if not await permission_service.is_user_active(user.id):
                await self._send_access_denied_message(update, user.id)
                return

            # Создаем или обновляем пользователя
            user_dto = UserCreateDTO.from_telegram_user(user)
            create_command = container.commands.create_user_command()
            created_user = await create_command.execute(user_dto)

            # Формируем приветственное сообщение
            welcome_text = self._get_welcome_text(created_user, user.first_name)

            # Получаем клавиатуру для роли пользователя
            reply_markup = self.keyboard.get_for_role(created_user.role)

            await update.message.reply_text(
                welcome_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )

            logger.info(f"✅ Приветствие отправлено пользователю {user.id}")

        except Exception as e:
            logger.error(f"❌ Ошибка в StartHandler: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при запуске бота. Попробуйте позже."
            )

    async def _send_access_denied_message(self, update: Update, telegram_id: int):
        """Отправка сообщения об отказе в доступе"""
        access_denied_text = f"""
🔒 *Доступ запрещен*

Ваш Telegram ID: `{telegram_id}`

Этот бот предназначен только для сотрудников компании.
У вас нет прав для использования системы.

*Если вы являетесь сотрудником:*
1. Сообщите свой Telegram ID администратору
2. Администратор добавит вас в систему
3. После этого напишите /start снова

*Ваш Telegram ID для администратора:* `{telegram_id}`

*Контакт администратора:* @admin_username
"""
        try:
            await update.message.reply_text(
                access_denied_text,
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove()  # Убираем клавиатуру
            )

            logger.warning(f"🚫 Отказ в доступе для пользователя {telegram_id}")

            # Дополнительно логируем для администраторов
            admin_log_text = (
                f"⚠️ *Попытка доступа неавторизованного пользователя*\n"
                f"• ID: `{telegram_id}`\n"
                f"• Username: @{update.effective_user.username or 'нет'}\n"
                f"• Имя: {update.effective_user.first_name or 'не указано'}\n"
                f"• Время: {update.message.date.strftime('%d.%m.%Y %H:%M')}"
            )

            # Можно добавить отправку уведомления администраторам
            await self._notify_admins(admin_log_text)

        except Exception as e:
            logger.error(f"❌ Ошибка при отправке сообщения об отказе: {e}")

    def _get_welcome_text(self, user, first_name: str) -> str:
        """Формирование приветственного текста в зависимости от роли"""

        if user.role == "main":
            return (
                f"👑 Добро пожаловать, {first_name}!\n\n"
                "Вы - <b>главный администратор</b> системы.\n"
                "Доступные функции:\n"
                "• Управление пользователями\n"
                "• Просмотр всех отчетов\n"
                "• Настройка системы\n"
                "• Регистрация новых администраторов"
            )

        if user.role == "zonal":
            return (
                f"🔧 Добро пожаловать, {first_name}!\n\n"
                "Вы - <b>зональный администратор</b>.\n"
                f"Зона: {user.zone_id or 'не назначена'}\n\n"
                "Доступные функции:\n"
                "• Просмотр отчетов по зоне\n"
                "• Управление пользователями зоны"
            )

        if user.role == "regional":
            return (
                f"🔧 Добро пожаловать, {first_name}!\n\n"
                "Вы - <b>региональный администратор</b>.\n"
                f"Регион: {user.region_id or 'не назначен'}\n\n"
                "Доступные функции:\n"
                "• Просмотр отчетов по региону\n"
                "• Управление пользователями региона"
            )

        return (
            f"👋 Добро пожаловать, {first_name}!\n\n"
            "Вы - <b>сотрудник</b> системы учета заправок.\n"
            f"Регион: {user.region_id or 'не назначен'}\n\n"
            "Для начала работы нажмите '⛽ Ввести заправку'"
        )

    # Дополнительный метод для уведомления администраторов (опционально)
    async def _notify_admins(self, message: str, context: ContextTypes.DEFAULT_TYPE = None):
        """Уведомление администраторов в реальном времени"""
        admin_ids = settings.get_superusers  # IDs администраторов

        for admin_id in admin_ids:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=message,
                    parse_mode="Markdown"
                )
            except Exception as e:
                logger.error(f"Не удалось уведомить администратора {admin_id}: {e}")
