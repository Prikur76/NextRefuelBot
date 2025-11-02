# src/core/config/scheduler.py

import asyncio
from datetime import datetime, timedelta
from typing import Any, Callable

from loguru import logger

from core.config.container import get_container


class ScheduledTask:
    """Класс для представления запланированной задачи"""

    def __init__(
        self,
        name: str,
        coroutine: Callable,
        interval: int,  # в секундах
        enabled: bool = True
    ):
        self.name = name
        self.coroutine = coroutine
        self.interval = interval
        self.enabled = enabled
        self.last_run: datetime = None
        self.next_run: datetime = None
        self.is_running = False
        self._calculate_next_run()

    def _calculate_next_run(self) -> None:
        """Расчёт времени следующего запуска"""
        now = datetime.now()
        base_time = self.last_run if self.last_run else now
        self.next_run = base_time + timedelta(seconds=self.interval)

    async def run(self) -> dict[str, Any]:
        """Запуск задачи"""
        if not self.enabled or self.is_running:
            return {"status": "skipped", "task": self.name}

        self.is_running = True
        try:
            logger.info(f"🚀 Запуск задачи: {self.name}")
            self.last_run = datetime.now()

            result = await self.coroutine()

            self._calculate_next_run()
            logger.success(f"✅ Задача завершена: {self.name}")

            return {
                "status": "success",
                "task": self.name,
                "result": result,
                "next_run": self.next_run
            }
        except Exception as e:
            logger.error(f"❌ Ошибка в задаче {self.name}: {e}")
            self._calculate_next_run()
            return {
                "status": "error",
                "task": self.name,
                "error": str(e),
                "next_run": self.next_run
            }
        finally:
            self.is_running = False


class TaskScheduler:
    """Планировщик задач"""

    def __init__(self):
        self.tasks: list[ScheduledTask] = []
        self.is_running = False
        self._stop_event = asyncio.Event()

    def add_task(self, task: ScheduledTask) -> None:
        """Добавление задачи в планировщик"""
        self.tasks.append(task)
        logger.info(f"📅 Добавлена задача: {task.name} (интервал: {task.interval}с)")

    def remove_task(self, task_name: str) -> bool:
        """Удаление задачи из планировщика"""
        for i, task in enumerate(self.tasks):
            if task.name == task_name:
                self.tasks.pop(i)
                logger.info(f"🗑️ Удалена задача: {task_name}")
                return True
        return False

    async def start(self) -> None:
        """Запуск планировщика"""
        if self.is_running:
            logger.warning("Планировщик уже запущен")
            return

        self.is_running = True
        self._stop_event.clear()
        logger.info("🚀 Запуск планировщика задач")

        try:
            while self.is_running and not self._stop_event.is_set():
                await self._run_pending_tasks()
                await asyncio.sleep(1)  # Проверка каждую секунду
        except asyncio.CancelledError:
            logger.info("Планировщик остановлен")
        finally:
            self.is_running = False

    async def stop(self) -> None:
        """Остановка планировщика"""
        self.is_running = False
        self._stop_event.set()
        logger.info("🛑 Остановка планировщика задач")

    async def _run_pending_tasks(self) -> None:
        """Запуск задач, которые должны быть выполнены"""
        now = datetime.now()

        for task in self.tasks:
            if task.enabled and task.next_run <= now:
                asyncio.create_task(task.run())

    def get_task_status(self) -> list[dict[str, Any]]:
        """Получение статуса всех задач"""
        status = []
        for task in self.tasks:
            status.append({
                "name": task.name,
                "enabled": task.enabled,
                "interval": task.interval,
                "last_run": task.last_run,
                "next_run": task.next_run
            })
        return status


# Создание глобального планировщика
scheduler = TaskScheduler()


# Предопределенные задачи
async def sync_cars_task():
    """Задача синхронизации автомобилей"""
    container = get_container()
    command = container.commands.sync_cars_command()
    result = await command.execute()
    return result.to_dict()


async def database_health_check_task():
    """Задача проверки здоровья базы данных"""
    from .database import db_manager

    is_healthy = await db_manager.health_check()
    return {"database_healthy": is_healthy}


async def setup_default_tasks():
    """Настройка задач по умолчанию"""
    if scheduler.get_task_status():  # Защита от дублирования
        return

    # Синхронизация автомобилей каждый час
    sync_task = ScheduledTask(
        name="sync_cars",
        coroutine=sync_cars_task,
        interval=300  # 1 час
    )

    # Проверка здоровья БД каждые 5 минут
    health_task = ScheduledTask(
        name="database_health_check",
        coroutine=database_health_check_task,
        interval=300  # 5 минут
    )

    scheduler.add_task(sync_task)
    scheduler.add_task(health_task)


async def start_scheduler():
    """Запуск планировщика с задачами по умолчанию"""
    await setup_default_tasks()
    await scheduler.start()
