#!/usr/bin/env python3
"""
Главный файл запуска приложения NextRefuelBot.

Запускает:
- FastAPI сервер
- Telegram бота
- Планировщик задач

Использование:
    python src/main.py
"""

import asyncio
import os
import signal
import sys

from loguru import logger

# Добавляем корень проекта в PYTHONPATH
# sys.path.append(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import uvicorn
from core.config.database import db_manager
from core.config.scheduler import scheduler as task_scheduler, start_scheduler
from core.config.settings import settings
from interfaces import start_telegram_bot, stop_telegram_bot
from interfaces.api.fastapi_app import create_fastapi_app


class Application:
    """Основной класс приложения"""

    def __init__(self):
        self.is_running = False
        self.api_task = None
        self.bot_task = None
        self.scheduler_task = None
        self.shutdown_event = asyncio.Event()

    async def initialize(self):
        """Инициализация приложения"""
        logger.info("🚀 Инициализация NextRefuelBot...")

        try:
            # Инициализация базы данных
            db_manager.init_database()
            await db_manager.create_tables()
            logger.info("✅ База данных инициализирована")

            # Проверка здоровья БД
            db_healthy = await db_manager.health_check()
            if not db_healthy:
                logger.warning("⚠️ База данных недоступна")

            logger.success("✅ Приложение инициализировано")

        except Exception as e:
            logger.error(f"❌ Ошибка инициализации: {e}")
            raise

    async def start_api_server(self):
        """Запуск FastAPI сервера"""
        try:
            app = create_fastapi_app()

            logger.info(f"🌐 Запуск API сервера на http://{settings.api.host}:{settings.api.port}")

            config = uvicorn.Config(
                app,
                host=settings.api.host,
                port=settings.api.port,
                log_level="info" if settings.debug else "warning",
                access_log=settings.debug
            )
            server = uvicorn.Server(config)

            await server.serve()

        except Exception as e:
            logger.error(f"❌ Ошибка API сервера: {e}")
            raise

    async def start_telegram_bot(self):
        """Запуск Telegram бота"""
        try:
            logger.info("🤖 Запуск Telegram бота...")
            await start_telegram_bot()
        except Exception as e:
            logger.error(f"❌ Ошибка Telegram бота: {e}")
            raise

    async def start_scheduler(self):
        """Запуск планировщика задач"""
        try:
            logger.info("⏰ Запуск планировщика задач...")
            await start_scheduler()
        except Exception as e:
            logger.error(f"❌ Ошибка планировщика: {e}")
            raise

    async def start_all_services(self):
        """Запуск всех сервисов"""
        tasks = []

        # Запуск API сервера в отдельной задаче
        self.api_task = asyncio.create_task(self.start_api_server())
        tasks.append(self.api_task)

        # Запуск Telegram бота
        self.bot_task = asyncio.create_task(self.start_telegram_bot())
        tasks.append(self.bot_task)

        # Запуск планировщика
        self.scheduler_task = asyncio.create_task(self.start_scheduler())
        tasks.append(self.scheduler_task)

        # Ожидание завершения всех задач или сигнала остановки
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)

    async def stop_all_services(self):
        """Корректная остановка всех сервисов"""
        logger.info("🛑 Остановка всех сервисов...")

        # Останавливаем планировщик
        if self.scheduler_task and not self.scheduler_task.done():
            await task_scheduler.stop()
            self.scheduler_task.cancel()

        # Останавливаем Telegram бота
        if self.bot_task and not self.bot_task.done():
            await stop_telegram_bot()
            self.bot_task.cancel()

        # Останавливаем API сервер
        if self.api_task and not self.api_task.done():
            self.api_task.cancel()

        # Ожидаем завершения всех задач
        tasks = [t for t in [self.api_task, self.bot_task, self.scheduler_task] if t and not t.done()]
        if tasks:
            await asyncio.wait(tasks, timeout=10.0)

        # Закрываем соединение с БД
        await db_manager.close_database()

        logger.info("✅ Все сервисы остановлены")

    def setup_signal_handlers(self):
        """Настройка обработчиков сигналов"""
        def signal_handler(signum, frame):
            logger.info(f"📶 Получен сигнал {signum}, завершение работы...")
            self.shutdown_event.set()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    async def run(self):
        """Основной цикл приложения"""
        self.setup_signal_handlers()

        try:
            await self.initialize()
            self.is_running = True

            # Запускаем все сервисы
            await self.start_all_services()

            # Ожидаем сигнала завершения
            await self.shutdown_event.wait()

        except KeyboardInterrupt:
            logger.info("⚠️ Прерывание пользователем")
        except Exception as e:
            logger.error(f"💥 Критическая ошибка: {e}")
        finally:
            await self.stop_all_services()
            self.is_running = False


async def run_single_service(service_name: str):
    """Запуск отдельного сервиса (для разработки)"""
    app = Application()
    await app.initialize()

    if service_name == "api":
        logger.info("🚀 Запуск только API сервера")
        await app.start_api_server()
    elif service_name == "bot":
        logger.info("🚀 Запуск только Telegram бота")
        await app.start_telegram_bot()
    elif service_name == "scheduler":
        logger.info("🚀 Запуск только планировщика")
        await app.start_scheduler()
    else:
        logger.error(f"❌ Неизвестный сервис: {service_name}")
        return


def setup_logging():
    """Настройка логирования"""
    logger.remove()  # Удаляем стандартный обработчик

    # Формат логов
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # Логи в консоль
    logger.add(
        sys.stdout,
        format=log_format,
        level=settings.log.level,
        colorize=True
    )

    # Логи в файл
    logger.add(
        settings.log.file,
        format=log_format,
        level=settings.log.level,
        rotation=settings.log.rotation,
        retention=settings.log.retention,
        compression="zip",
        enqueue=True
    )

    logger.info("📝 Логирование настроено")


def print_banner():
    """Вывод баннера приложения"""
    banner = f"""
    ╔════════════════════════════════════════════════════════════════════════╗
    ║                                                                        ║
    ║    🚗 NextRefuelBot - Система учета заправок                           ║
    ║                                                                        ║
    ║    Версия: {settings.version:<47}             ║
    ║    Режим:   {'DEBUG' if settings.debug else 'PRODUCTION':<47}            ║
    ║                                                                        ║
    ║    Запуск сервисов:                                                    ║
    ║    🌐 API:        http://{settings.api.host}:{settings.api.port:<36}║
    ║    🤖 Telegram:   Бот                                                  ║
    ║    ⏰ Scheduler:  Фоновые задачи                                       ║
    ║                                                                        ║
    ╚════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


async def main():
    """Главная функция"""
    setup_logging()
    print_banner()

    # Проверка аргументов командной строки
    if len(sys.argv) > 1:
        service_name = sys.argv[1].lower()
        await run_single_service(service_name)
    else:
        # Запуск всех сервисов
        app = Application()
        await app.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Завершение работы")
    except Exception as e:
        logger.critical(f"💥 Необработанная ошибка: {e}")
        sys.exit(1)
    finally:
        logger.info("✅ Приложение завершено")
