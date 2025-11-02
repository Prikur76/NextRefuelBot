# src/infrastructure/messaging/telegram_bot_client.py

from typing import Any, Callable, Optional

from telegram.ext import Application, ApplicationBuilder, CommandHandler, MessageHandler
from telegram.request import HTTPXRequest

from core.config.settings import settings


class TelegramBotClient:
    """Клиент для работы с Telegram Bot API"""

    def __init__(self, token: str = None):
        self.token = token or settings.bot.token.get_secret_value()
        self.application: Optional[Application] = None
        self.handlers = []

    async def initialize(self) -> None:
        """Инициализация бота"""
        if self.application:
            return

        request = HTTPXRequest(
            connect_timeout=20,
            read_timeout=20,
            write_timeout=20,
            pool_timeout=10
        )

        self.application = (
            ApplicationBuilder()
            .token(self.token)
            .request(request)
            .build()
        )

    def add_command_handler(self, command: str, callback: Callable) -> None:
        """Добавление обработчика команд"""
        self.handlers.append(CommandHandler(command, callback))

    def add_message_handler(
        self,
        filter: Any = None,
        callback: Optional[Callable] = None,
        group: Optional[int] = None
    ) -> None:
        """Добавление обработчика сообщений"""
        # Если передали уже готовый MessageHandler
        from telegram.ext import MessageHandler
        if isinstance(filter, MessageHandler):
            handler = filter
        else:
            if filter is None or callback is None:
                raise ValueError(
                    "add_message_handler() требует либо готовый MessageHandler, "
                    "либо два аргумента: filter и callback"
                )
            handler = MessageHandler(filter, callback)

        if group is not None:
            self.handlers.append((handler, group))
        else:
            self.handlers.append(handler)



    def add_conversation_handler(self, conversation_handler: Any) -> None:
        """Добавление обработчика диалога"""
        self.handlers.append(conversation_handler)

    async def start_polling(self) -> None:
        """Запуск бота в режиме polling"""
        if not self.application:
            await self.initialize()

        # Регистрируем все обработчики
        for handler in self.handlers:
            if isinstance(handler, tuple):
                h, group = handler
                self.application.add_handler(h, group=group)
            else:
                self.application.add_handler(handler)

        # Запускаем бота
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()


    async def stop_polling(self) -> None:
        """Остановка бота"""
        if self.application:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()


    async def send_message(
        self,
        chat_id: int,
        text: str,
        parse_mode: Optional[str] = None,
        reply_markup: Optional[Any] = None
    ) -> None:
        """Отправка сообщения"""
        if not self.application:
            await self.initialize()

        await self.application.bot.send_message(
            chat_id=chat_id,
            text=text,
            parse_mode=parse_mode,
            reply_markup=reply_markup
        )

    async def answer_callback_query(
        self,
        callback_query_id: str,
        text: Optional[str] = None
    ) -> None:
        """Ответ на callback query"""
        if not self.application:
            await self.initialize()

        await self.application.bot.answer_callback_query(
            callback_query_id=callback_query_id,
            text=text
        )
