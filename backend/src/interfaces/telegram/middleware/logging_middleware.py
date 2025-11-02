# src/interfaces/telegram/middleware/logging_middleware.py

from functools import wraps
from telegram import Update
from telegram.ext import ContextTypes
from loguru import logger


def logging_middleware(handler):
    @wraps(handler)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message:
            msg = f"📨 {update.effective_user.username or update.effective_user.id}: '{update.message.text}'"
        elif update.callback_query:
            msg = f"🔘 {update.effective_user.username or update.effective_user.id}: '{update.callback_query.data}'"
        else:
            msg = f"🔄 Обновление от {update.effective_user.id}"

        logger.info(msg)

        try:
            return await handler(update, context)
        except Exception as e:
            logger.error(f"❌ Ошибка в обработчике: {e}")
            raise

    return wrapper
