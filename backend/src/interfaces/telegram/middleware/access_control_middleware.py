# src/interfaces/telegram/middleware/access_control_middleware.py

from functools import wraps
from loguru import logger
from telegram import ReplyKeyboardRemove, Update
from telegram.ext import ContextTypes

from core.config.container import get_container

container = get_container()


def access_control_middleware(handler):
    """
    Middleware для контроля доступа.
    Проверяет, разрешён ли пользователь, и пропускает или блокирует выполнение.
    """
    @wraps(handler)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            return await handler(update, context)

        # Пропускаем команду /start для всех
        if update.message and update.message.text and update.message.text.startswith('/start'):
            return await handler(update, context)

        # Пропускаем команды администраторов
        if update.message and update.message.text and update.message.text.startswith('/admin'):
            return await handler(update, context)

        # Проверяем доступ
        permission_service = container.services.user_permission_service()
        is_allowed = await permission_service.is_user_allowed(user.id)

        if not is_allowed:
            await _send_access_denied(update, user.id)
            return None  # Прерываем цепочку

        # Если доступ есть — вызываем оригинальный handler
        return await handler(update, context)

    return wrapper


async def _send_access_denied(update: Update, telegram_id: int):
    """Отправка сообщения об отказе"""
    access_denied_text = f"""
🔒 *Доступ запрещен*

Ваш Telegram ID: `{telegram_id}`

У вас нет прав для использования этого бота.
Этот бот предназначен только для сотрудников компании.

Если вы являетесь сотрудником, обратитесь к администратору для получения доступа.

*Контакт администратора:* @admin_username
"""
    try:
        if update.message:
            await update.message.reply_text(
                access_denied_text,
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardRemove()
            )
        elif update.callback_query:
            await update.callback_query.message.reply_text(
                access_denied_text,
                parse_mode="Markdown"
            )
            await update.callback_query.answer()

        logger.warning(f"🚫 Отказ в доступе для пользователя {telegram_id}")

    except Exception as e:
        logger.error(f"Ошибка при отправке сообщения об отказе: {e}")
