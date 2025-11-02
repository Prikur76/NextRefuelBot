# src/interfaces/telegram/middleware/logging_middleware.py

from loguru import logger
from telegram import Update
from telegram.ext import ContextTypes


class LoggingMiddleware:
    """Middleware для логирования событий бота"""

    async def __call__(self, handler, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка события с логированием"""

        # Логируем входящее сообщение
        if update.message:
            await self._log_message(update.message)
        elif update.callback_query:
            await self._log_callback_query(update.callback_query)

        # Вызываем следующий обработчик
        try:
            return await handler(update, context)
        except Exception as e:
            logger.error(f"❌ Ошибка в обработчике: {e}")
            raise

    async def _log_message(self, message):
        """Логирование текстового сообщения"""
        user = message.from_user
        log_message = (
            f"📨 Сообщение от {user.username or user.id}: "
            f"'{message.text}'"
        )
        logger.info(log_message)

    async def _log_callback_query(self, callback_query):
        """Логирование callback query"""
        user = callback_query.from_user
        log_message = (
            f"🔘 Callback от {user.username or user.id}: "
            f"'{callback_query.data}'"
        )
        logger.info(log_message)
