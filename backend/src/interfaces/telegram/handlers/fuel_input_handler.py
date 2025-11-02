# src/interfaces/telegram/handlers/fuel_input_handler.py

from datetime import datetime, timezone

from loguru import logger
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters

from ..keyboards.cancel_keyboard import CancelKeyboard
from ..keyboards.main_keyboard import MainKeyboard
from application.dto.fuel_record_dto import FuelRecordDTO
from application.queries.get_cars_query import GetCarsQuery
from core.config.container import get_container


container = get_container()


class FuelInputHandler:
    """Обработчик ввода данных о заправке"""

    def __init__(self):
        self.cancel_keyboard = CancelKeyboard()
        self.main_keyboard = MainKeyboard()
        self.states = {
            'WAITING_CAR': 1,
            'WAITING_LITERS': 2
        }

    async def start_fuel_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начало процесса ввода заправки"""
        try:
            user = update.effective_user
            logger.info(f"⛽ Пользователь {user.id} начал ввод заправки")

            await update.message.reply_text(
                "Введите госномер автомобиля:",
                reply_markup=self.cancel_keyboard.get()
            )

            return self.states['WAITING_CAR']

        except Exception as e:
            logger.error(f"❌ Ошибка в start_fuel_input: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка. Попробуйте позже.",
                reply_markup=self.main_keyboard.get_for_user(user.id)
            )
            return ConversationHandler.END

    async def process_car_number(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка ввода госномера"""
        try:
            car_number = update.message.text.strip().upper()
            user = update.effective_user

            # Проверяем существование автомобиля
            cars_query: GetCarsQuery = container.queries.get_cars_query()
            car = await cars_query.get_by_number(car_number)

            if not car:
                await update.message.reply_text(
                    f"❌ Автомобиль с номером '{car_number}' не найден.\n"
                    "Пожалуйста, введите корректный госномер:",
                    reply_markup=self.cancel_keyboard.get()
                )
                return self.states['WAITING_CAR']

            if not car.is_active():
                await update.message.reply_text(
                    f"❌ Автомобиль '{car_number}' не активен.\n"
                    "Пожалуйста, выберите другой автомобиль:",
                    reply_markup=self.cancel_keyboard.get()
                )
                return self.states['WAITING_CAR']

            # Сохраняем данные в контексте
            context.user_data['car_number'] = car_number
            context.user_data['car_info'] = car

            await update.message.reply_text(
                f"🚗 Автомобиль: {car_number}\n"
                f"Модель: {car.model or 'Не указана'}\n"
                f"Подразделение: {car.department or 'Не указано'}\n\n"
                "Введите количество литров:",
                reply_markup=self.cancel_keyboard.get()
            )

            return self.states['WAITING_LITERS']

        except Exception as e:
            logger.error(f"❌ Ошибка в process_car_number: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка. Попробуйте позже.",
                reply_markup=self.main_keyboard.get_for_user(user.id)
            )
            return ConversationHandler.END

    async def process_liters(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка ввода количества литров"""
        try:
            liters_text = update.message.text.replace(',', '.').strip()
            user = update.effective_user

            # Парсим количество литров
            try:
                max_limit = 200
                min_limit = 1
                liters = float(liters_text)
                if liters <= min_limit or liters > max_limit:
                    raise ValueError("Некорректное значение")
            except ValueError:
                await update.message.reply_text(
                    "❌ Введите корректное число литров (от 0.1 до 200):",
                    reply_markup=self.cancel_keyboard.get()
                )
                return self.states['WAITING_LITERS']

            # Получаем сохраненные данные
            car_number = context.user_data.get('car_number')
            car_info = context.user_data.get('car_info')

            if not car_number or not car_info:
                await update.message.reply_text(
                    "❌ Ошибка данных. Начните заново.",
                    reply_markup=self.main_keyboard.get_for_user(user.id)
                )
                return ConversationHandler.END

            # Создаем DTO и выполняем команду
            fuel_dto = FuelRecordDTO.from_user_input(
                telegram_id=user.id,
                car_number=car_number,
                liters=liters,
                timestamp=datetime.now(timezone.utc)
            )

            add_command = container.commands.add_fuel_record_command()
            saved_record = await add_command.execute(fuel_dto)

            # Формируем сообщение об успехе
            success_text = (
                f"✅ *Заправка успешно сохранена!*\n\n"
                f"*Госномер:* {car_number}\n"
                f"*Литры:* {liters:.1f} л\n"
                f"*Модель:* {car_info.model or 'Не указана'}\n"
                f"*Подразделение:* {car_info.department or 'Не указано'}\n"
                f"*Регион:* {car_info.region or 'Не указан'}\n"
                f"*Время:* {saved_record.timestamp.strftime('%d.%m.%Y %H:%M')}\n"
                f"*ID записи:* #{saved_record.id}"
            )

            await update.message.reply_text(
                success_text,
                parse_mode="Markdown",
                reply_markup=self.main_keyboard.get_for_user(user.id)
            )

            logger.info(f"✅ Пользователь {user.id} добавил заправку: {car_number} - {liters} л")

            # Очищаем данные контекста
            context.user_data.clear()

            return ConversationHandler.END

        except ValueError as e:
            await update.message.reply_text(
                f"❌ {str(e)}",
                reply_markup=self.cancel_keyboard.get()
            )
            return self.states['WAITING_LITERS']
        except Exception as e:
            logger.error(f"❌ Ошибка в process_liters: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при сохранении. Попробуйте позже.",
                reply_markup=self.main_keyboard.get_for_user(user.id)
            )
            return ConversationHandler.END

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отмена процесса ввода"""
        user = update.effective_user

        # Очищаем данные контекста
        context.user_data.clear()

        await update.message.reply_text(
            "❌ Ввод заправки отменен.",
            reply_markup=self.main_keyboard.get_for_user(user.id)
        )

        logger.info(f"❌ Пользователь {user.id} отменил ввод заправки")

        return ConversationHandler.END

    def get_conversation_handler(self):
        """Создание ConversationHandler для ввода заправки"""
        return ConversationHandler(
            entry_points=[
                MessageHandler(
                    filters.Regex("^⛽ Ввести заправку$"),
                    self.start_fuel_input
                )
            ],
            states={
                self.states['WAITING_CAR']: [
                    MessageHandler(
                        filters.TEXT & ~filters.COMMAND,
                        self.process_car_number
                    )
                ],
                self.states['WAITING_LITERS']: [
                    MessageHandler(
                        filters.TEXT & ~filters.COMMAND,
                        self.process_liters
                    )
                ],
            },
            fallbacks=[
                MessageHandler(
                    filters.Regex("^❌ Отмена$"),
                    self.cancel
                ),
                CommandHandler("cancel", self.cancel)
            ],
            per_user=True
        )
