# src/interfaces/telegram/middleware/telegram_bot.py

from typing import Optional

from loguru import logger
from telegram import Update
from telegram.ext import MessageHandler, CommandHandler, ConversationHandler, CallbackQueryHandler, filters

from .handlers.admin_access_handler import AdminAccessHandler
from .handlers.start_handler import StartHandler
from .middleware.access_control_middleware import access_control_middleware
from .middleware.logging_middleware import logging_middleware
# from .middleware.access_control_middleware import AccessControlMiddleware

from infrastructure.messaging.telegram_bot_client import TelegramBotClient
from core.config.container import get_container


container = get_container()


class TelegramBot:
    """Основной класс Telegram бота"""

    def __init__(self):
        self.bot_client: Optional[TelegramBotClient] = None
        self.is_running = False

    async def initialize(self) -> None:
        """Инициализация бота"""
        logger.info("🤖 Инициализация Telegram бота...")

        self.bot_client = container.clients.telegram_bot_client()
        await self.bot_client.initialize()

        # Регистрируем обработчики
        await self._register_handlers()

        logger.info("✅ Telegram бот инициализирован")

    async def _register_handlers(self) -> None:
        """Регистрация всех обработчиков"""
        # Создаём экземпляры middleware
        # === Регистрируем middleware ===

        # Важно: используем Application напрямую
        # self.bot_client.application.add_handler(
        #     MessageHandler(filters.ALL, access_middleware),
        #     group=0  # Выполняется первым
        # )
        # self.bot_client.application.add_handler(
        #     CallbackQueryHandler(access_middleware),
        #     group=0
        # )

        # Существующие обработчики...
        start_handler = StartHandler()
        admin_handler = AdminAccessHandler()

        # Комбинированный декоратор: логирование → доступ → обработчик
        def guarded(handler):
            return access_control_middleware(logging_middleware(handler))

        # Административные команды
        self.bot_client.add_command_handler(
                    "start",
                    guarded(start_handler.handle)
                )
        self.bot_client.add_command_handler(
            "admin_access",
            guarded(admin_handler.handle_admin_access)
        )

        # Conversation handler — нужно обернуть entry_points и states
        conv_handler = admin_handler.get_conversation_handler()

        # Заменяем callback'и в conversation handler
        for state in conv_handler.states.values():
            for handler in state:
                if hasattr(handler, 'callback'):
                    original_callback = handler.callback
                    handler.callback = guarded(original_callback)

        self.bot_client.add_conversation_handler(conv_handler)

        # Обработчики кнопок админки
        self.bot_client.add_message_handler(
            filters.Regex("^👥 Список пользователей$"),
            guarded(admin_handler.handle_list_users)
        )
        self.bot_client.add_message_handler(
            filters.Regex("^📊 Статистика$"),
            guarded(admin_handler.handle_stats)
        )

    async def _help_command(self, update, context):
        """Обработчик команды /help"""
        help_text = """
🤖 *NextRefuelBot - Помощь*

*Основные команды:*
/start - Начать работу с ботом
/help - Показать это сообщение

*Функции:*
⛽ Ввести заправку - Добавить запись о заправке
📋 История - Просмотреть историю заправок
📊 Мои отчёты - Получить отчеты по заправкам

*Для администраторов:*
🛠️ Админка - Панель администратора

*Поддержка:*
Если у вас возникли проблемы, обратитесь к администратору.
        """
        await update.message.reply_text(help_text, parse_mode="Markdown")

    async def start(self) -> None:
        """Запуск бота"""
        if self.is_running:
            logger.warning("Бот уже запущен")
            return

        await self.initialize()
        self.is_running = True

        logger.info("🚀 Запуск Telegram бота...")

        try:
            await self.bot_client.start_polling()
        except Exception as e:
            logger.error(f"❌ Ошибка при работе бота: {e}")
            self.is_running = False
            raise

    async def stop(self) -> None:
        """Остановка бота"""
        if not self.is_running or not self.bot_client:
            return

        logger.info("🛑 Остановка Telegram бота...")

        try:
            await self.bot_client.stop_polling()
            self.is_running = False
            logger.info("✅ Telegram бот остановлен")
        except Exception as e:
            logger.error(f"❌ Ошибка при остановке бота: {e}")


# Глобальный экземпляр бота
telegram_bot = TelegramBot()


async def start_telegram_bot():
    """Функция для запуска бота"""
    await telegram_bot.start()


async def stop_telegram_bot():
    """Функция для остановки бота"""
    await telegram_bot.stop()
