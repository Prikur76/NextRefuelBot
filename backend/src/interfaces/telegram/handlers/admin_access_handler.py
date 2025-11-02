# src/interfaces/telegram/handlers/admin_access_handler.py

from loguru import logger
from telegram import KeyboardButton, ReplyKeyboardMarkup, Update
from telegram.ext import CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters

from application.commands.manage_access_commands import AddUserToWhitelistCommand
from application.queries.get_whitelist_stats_query import GetWhitelistStatsQuery
from application.queries.list_allowed_users_query import ListAllowedUsersQuery
from core.config.container import get_container


container = get_container()


class AdminAccessHandler:
    """Обработчик административных команд для управления доступом"""

    def __init__(self):
        self.states = {
            'WAITING_USER_ID': 1,
            'WAITING_USER_INFO': 2
        }

    async def handle_admin_access(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /admin_access"""
        user = update.effective_user

        # Проверяем права администратора
        permission_service = container.services.user_permission_service()
        if not await permission_service.can_manage_access(user):
            await update.message.reply_text("❌ Недостаточно прав для управления доступом.")
            return

        # Показываем меню управления доступом
        keyboard = [
            [KeyboardButton("👥 Список пользователей"), KeyboardButton("📊 Статистика")],
            [KeyboardButton("➕ Добавить пользователя"), KeyboardButton("➖ Удалить пользователя")],
            [KeyboardButton("🔙 Назад")]
        ]

        await update.message.reply_text(
            "🛠️ *Управление доступом*\n\n"
            "Выберите действие:",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )

    async def handle_list_users(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать список разрешенных пользователей"""
        query: ListAllowedUsersQuery = container.queries.list_allowed_users_query()
        users = await query.execute(active_only=True)

        if not users:
            await update.message.reply_text("📝 Список разрешенных пользователей пуст.")
            return

        text = "👥 *Разрешенные пользователи:*\n\n"
        for i, user in enumerate(users, 1):
            user_info = f"`{user.telegram_id}`"
            if user.full_name:
                user_info += f" - {user.full_name}"
            if user.username:
                user_info += f" (@{user.username})"
            if user.department:
                user_info += f" | {user.department}"

            text += f"{i}. {user_info}\n"

        # Добавляем статистику
        stats_query: GetWhitelistStatsQuery = container.queries.get_whitelist_stats_query()
        stats = await stats_query.execute()
        text += f"\n📊 Всего: {stats['active']} активных, {stats['inactive']} неактивных"

        await update.message.reply_text(text, parse_mode="Markdown")

    async def handle_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статистику доступа"""
        query: GetWhitelistStatsQuery = container.queries.get_whitelist_stats_query()
        stats = await query.execute()

        text = (
            "📊 *Статистика доступа*\n\n"
            f"• 👥 Всего пользователей: {stats['total']}\n"
            f"• ✅ Активных: {stats['active']}\n"
            f"• ❌ Неактивных: {stats['inactive']}\n"
            f"• 👑 Суперпользователей: {len(container.services.user_permission_service().superusers)}"
        )

        await update.message.reply_text(text, parse_mode="Markdown")

    async def start_add_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начало процесса добавления пользователя"""
        await update.message.reply_text(
            "➕ *Добавление пользователя*\n\n"
            "Введите Telegram ID пользователя:",
            parse_mode="Markdown"
        )
        return self.states['WAITING_USER_ID']

    async def process_user_id(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка ввода Telegram ID"""
        try:
            telegram_id = int(update.message.text.strip())
            context.user_data['telegram_id'] = telegram_id

            await update.message.reply_text(
                f"Telegram ID: `{telegram_id}`\n\n"
                "Теперь введите информацию о пользователе в формате:\n"
                "`ФИО, Отдел, Регион, Примечания`\n\n"
                "*Пример:*\n"
                "`Иванов Иван, Отдел продаж, Москва, Новый сотрудник`",
                parse_mode="Markdown"
            )
            return self.states['WAITING_USER_INFO']

        except ValueError:
            await update.message.reply_text("❌ Неверный формат Telegram ID. Введите число:")
            return self.states['WAITING_USER_ID']

    async def process_user_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка информации о пользователе"""
        try:
            telegram_id = context.user_data['telegram_id']
            user_info = update.message.text.strip().split(',')
            min_user_info_length = 3

            full_name = user_info[0].strip() if len(user_info) > min_user_info_length else None
            department = user_info[1].strip() if len(user_info) > min_user_info_length else None
            region = user_info[2].strip() if len(user_info) > min_user_info_length else None
            notes = user_info[3].strip() if len(user_info) > min_user_info_length else None

            # Добавляем пользователя
            command: AddUserToWhitelistCommand = container.commands.add_user_to_whitelist_command()
            user = await command.execute(
                telegram_id=telegram_id,
                added_by=update.effective_user.id,
                full_name=full_name,
                department=department,
                region=region,
                notes=notes
            )

            await update.message.reply_text(
                f"✅ Пользователь успешно добавлен!\n\n"
                f"• ID: `{user.telegram_id}`\n"
                f"• ФИО: {user.full_name or 'Не указано'}\n"
                f"• Отдел: {user.department or 'Не указан'}\n"
                f"• Регион: {user.region or 'Не указан'}\n"
                f"• Примечания: {user.notes or 'Нет'}\n\n"
                f"Пользователь может теперь использовать бота командой /start",
                parse_mode="Markdown"
            )

            logger.info(f"✅ Администратор {update.effective_user.id} добавил пользователя {telegram_id}")

            return ConversationHandler.END

        except ValueError as e:
            await update.message.reply_text(f"❌ {str(e)}")
            return ConversationHandler.END
        except Exception as e:
            await update.message.reply_text("❌ Произошла ошибка при добавлении пользователя.")
            logger.error(f"Ошибка добавления пользователя: {e}")
            return ConversationHandler.END

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отмена процесса"""
        await update.message.reply_text("❌ Добавление пользователя отменено.")
        return ConversationHandler.END

    def get_conversation_handler(self):
        """Получение ConversationHandler для добавления пользователей"""
        return ConversationHandler(
            entry_points=[
                MessageHandler(
                    filters.Regex("^➕ Добавить пользователя$"),
                    self.start_add_user
                )
            ],
            states={
                self.states['WAITING_USER_ID']: [
                    MessageHandler(
                        filters.TEXT & ~filters.COMMAND,
                        self.process_user_id
                    )
                ],
                self.states['WAITING_USER_INFO']: [
                    MessageHandler(
                        filters.TEXT & ~filters.COMMAND,
                        self.process_user_info
                    )
                ],
            },
            fallbacks=[
                MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel),
                CommandHandler("cancel", self.cancel)
            ]
        )
