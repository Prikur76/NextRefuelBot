# src/interfaces/telegram/handlers/report_handler.py

from datetime import date, datetime, timedelta

from loguru import logger
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, ContextTypes, ConversationHandler, MessageHandler, filters

from ..keyboards.cancel_keyboard import CancelKeyboard
from ..keyboards.inline_keyboard import InlineKeyboard
from ..keyboards.main_keyboard import MainKeyboard
from ..states.report_states import (
    PeriodType,
    ReportContext,
    ReportFilters,
    ReportStates,
    ReportType,
    get_available_report_types,
    get_report_type_description,
)
from application.queries.get_cars_query import GetCarsQuery
from application.queries.get_user_records_query import GetUserRecordsQuery
from core.config.container import get_container


container = get_container()


class ReportHandler:
    """Обработчик для работы с отчетами"""

    def __init__(self):
        self.keyboard = MainKeyboard()
        self.cancel_keyboard = CancelKeyboard()
        self.inline_keyboard = InlineKeyboard()

    def get_message_filter(self):
        """Получение фильтра для простых отчетов"""
        return filters.Regex("^📋 История$") | filters.Regex("^📊 Мои отчёты$")

    def get_conversation_handler(self):
        """Создание ConversationHandler для расширенных отчетов"""
        return ConversationHandler(
            entry_points=[
                MessageHandler(
                    filters.Regex("^📈 Расширенные отчёты$"),
                    self.start_extended_reports
                )
            ],
            states={
                ReportStates.WAITING_REPORT_TYPE.value: [
                    CallbackQueryHandler(self.process_report_type, pattern="^report_type:"),
                    MessageHandler(filters.Regex("^🔙 Назад$"), self.go_back),
                    MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel)
                ],
                ReportStates.WAITING_PERIOD_TYPE.value: [
                    CallbackQueryHandler(self.process_period_type, pattern="^period:"),
                    MessageHandler(filters.Regex("^🔙 Назад$"), self.go_back),
                    MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel)
                ],
                ReportStates.WAITING_DATE_FROM.value: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.process_date_from),
                    MessageHandler(filters.Regex("^🔙 Назад$"), self.go_back),
                    MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel)
                ],
                ReportStates.WAITING_DATE_TO.value: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.process_date_to),
                    MessageHandler(filters.Regex("^🔙 Назад$"), self.go_back),
                    MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel)
                ],
                ReportStates.WAITING_CAR_SELECTION.value: [
                    CallbackQueryHandler(self.process_car_selection, pattern="^car_select:"),
                    MessageHandler(filters.Regex("^🔙 Назад$"), self.go_back),
                    MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel)
                ],
                ReportStates.WAITING_EXPORT_FORMAT.value: [
                    CallbackQueryHandler(self.process_export_format, pattern="^export:"),
                    MessageHandler(filters.Regex("^🔙 Назад$"), self.go_back),
                    MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel)
                ],
            },
            fallbacks=[
                MessageHandler(filters.Regex("^❌ Отмена$"), self.cancel),
                MessageHandler(filters.Regex("^🔙 В меню$"), self.cancel),
                MessageHandler(filters.COMMAND, self.cancel)
            ],
            per_user=True,
            name="report_conversation"
        )

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка запроса отчетов"""
        try:
            user = update.effective_user
            message_text = update.message.text

            logger.info(f"📊 Пользователь {user.id} запросил отчет: {message_text}")

            if message_text == "📋 История":
                await self._show_recent_history(update, user.id)
            elif message_text == "📊 Мои отчёты":
                await self._show_user_statistics(update, user.id)

        except Exception as e:
            logger.error(f"❌ Ошибка в ReportHandler: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при формировании отчета. Попробуйте позже.",
                reply_markup=self.keyboard.get_for_user(user.id)
            )

    async def start_extended_reports(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начало процесса расширенных отчетов"""
        try:
            user = update.effective_user

            # Получаем информацию о пользователе для определения роли
            user_repo = container.repositories.user_repository()
            user_entity = await user_repo.get_by_telegram_id(user.id)
            user_role = user_entity.role if user_entity else "staff"

            # Инициализируем контекст отчета
            report_context = ReportContext(user.id, user_role)
            context.user_data['report_context'] = report_context.to_dict()

            await self._show_report_type_selection(update, report_context)

            return ReportStates.WAITING_REPORT_TYPE.value

        except Exception as e:
            logger.error(f"❌ Ошибка при запуске расширенных отчетов: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при запуске отчетов.",
                reply_markup=self.keyboard.get_for_user(user.id)
            )
            return ConversationHandler.END

    async def process_report_type(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка выбора типа отчета"""
        try:
            query = update.callback_query
            await query.answer()

            report_type_value = query.data.replace('report_type:', '')
            report_context = ReportContext.from_dict(context.user_data['report_context'])

            # Обновляем фильтры
            report_context.filters.report_type = ReportType(report_type_value)
            report_context.set_state(ReportStates.WAITING_PERIOD_TYPE)
            context.user_data['report_context'] = report_context.to_dict()

            # В зависимости от типа отчета переходим к следующему шагу
            if report_context.filters.report_type == ReportType.PERIOD_REPORT:
                await self._show_period_selection(update, report_context)
            elif report_context.filters.report_type == ReportType.CAR_REPORT:
                await self._show_car_selection(update, report_context)
            else:
                # Для других типов сразу переходим к генерации
                await self._generate_report(update, report_context)
                return ConversationHandler.END

            return report_context.current_state.value

        except Exception as e:
            logger.error(f"❌ Ошибка при выборе типа отчета: {e}")
            await update.callback_query.message.reply_text(
                "❌ Ошибка при выборе типа отчета.",
                reply_markup=self.keyboard.get_for_user(update.effective_user.id)
            )
            return ConversationHandler.END

    async def process_period_type(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка выбора типа периода"""
        try:
            query = update.callback_query
            await query.answer()

            period_value = query.data.replace('period:', '')
            report_context = ReportContext.from_dict(context.user_data['report_context'])

            if period_value == "custom":
                # Запрос произвольной даты
                report_context.filters.period_type = PeriodType.CUSTOM
                report_context.set_state(ReportStates.WAITING_DATE_FROM)
                context.user_data['report_context'] = report_context.to_dict()

                await query.edit_message_text(
                    "📅 Введите начальную дату в формате ДД.ММ.ГГГГ:\n\n"
                    "*Пример:* 15.12.2023",
                    parse_mode="Markdown",
                    reply_markup=self.inline_keyboard.get_cancel_keyboard()
                )
            else:
                # Стандартные периоды
                report_context.filters.period_type = PeriodType(period_value)
                context.user_data['report_context'] = report_context.to_dict()

                await self._generate_report(update, report_context)
                return ConversationHandler.END

            return report_context.current_state.value

        except Exception as e:
            logger.error(f"❌ Ошибка при выборе периода: {e}")
            await update.callback_query.message.reply_text(
                "❌ Ошибка при выборе периода.",
                reply_markup=self.keyboard.get_for_user(update.effective_user.id)
            )
            return ConversationHandler.END

    async def process_date_from(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка ввода даты начала"""
        try:
            report_context = ReportContext.from_dict(context.user_data['report_context'])

            # Парсим дату
            date_text = update.message.text.strip()
            date_from = datetime.strptime(date_text, '%d.%m.%Y').date()

            report_context.filters.date_from = date_from
            report_context.set_state(ReportStates.WAITING_DATE_TO)
            context.user_data['report_context'] = report_context.to_dict()

            await update.message.reply_text(
                "📅 Введите конечную дату в формате ДД.ММ.ГГГГ:\n\n"
                "*Пример:* 20.12.2023",
                parse_mode="Markdown",
                reply_markup=self.cancel_keyboard.get()
            )

            return report_context.current_state.value

        except ValueError:
            await update.message.reply_text(
                "❌ Неверный формат даты. Используйте ДД.ММ.ГГГГ\n\n"
                "*Пример:* 15.12.2023",
                parse_mode="Markdown",
                reply_markup=self.cancel_keyboard.get()
            )
            return ReportStates.WAITING_DATE_FROM.value
        except Exception as e:
            logger.error(f"❌ Ошибка при вводе даты: {e}")
            await update.message.reply_text(
                "❌ Ошибка при обработке даты.",
                reply_markup=self.keyboard.get_for_user(update.effective_user.id)
            )
            return ConversationHandler.END

    async def process_date_to(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка ввода даты окончания"""
        try:
            report_context = ReportContext.from_dict(context.user_data['report_context'])

            # Парсим дату
            date_text = update.message.text.strip()
            date_to = datetime.strptime(date_text, '%d.%m.%Y').date()

            # Проверяем, что дата окончания не раньше даты начала
            if date_to < report_context.filters.date_from:
                await update.message.reply_text(
                    "❌ Дата окончания не может быть раньше даты начала.",
                    reply_markup=self.cancel_keyboard.get()
                )
                return ReportStates.WAITING_DATE_TO.value

            report_context.filters.date_to = date_to
            context.user_data['report_context'] = report_context.to_dict()

            await self._generate_report(update, report_context)
            return ConversationHandler.END

        except ValueError:
            await update.message.reply_text(
                "❌ Неверный формат даты. Используйте ДД.ММ.ГГГГ\n\n"
                "*Пример:* 20.12.2023",
                parse_mode="Markdown",
                reply_markup=self.cancel_keyboard.get()
            )
            return ReportStates.WAITING_DATE_TO.value
        except Exception as e:
            logger.error(f"❌ Ошибка при вводе даты: {e}")
            await update.message.reply_text(
                "❌ Ошибка при обработке даты.",
                reply_markup=self.keyboard.get_for_user(update.effective_user.id)
            )
            return ConversationHandler.END

    async def process_car_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка выбора автомобиля"""
        try:
            query = update.callback_query
            await query.answer()

            car_number = query.data.replace('car_select:', '')
            report_context = ReportContext.from_dict(context.user_data['report_context'])

            report_context.filters.car_number = car_number
            context.user_data['report_context'] = report_context.to_dict()

            await self._generate_report(update, report_context)
            return ConversationHandler.END

        except Exception as e:
            logger.error(f"❌ Ошибка при выборе автомобиля: {e}")
            await update.callback_query.message.reply_text(
                "❌ Ошибка при выборе автомобиля.",
                reply_markup=self.keyboard.get_for_user(update.effective_user.id)
            )
            return ConversationHandler.END

    async def process_export_format(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка выбора формата экспорта"""
        # TODO: Реализовать при добавлении функционала экспорта
        pass

    async def go_back(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Возврат к предыдущему шагу"""
        try:
            report_context = ReportContext.from_dict(context.user_data['report_context'])

            if report_context.go_back():
                context.user_data['report_context'] = report_context.to_dict()

                if report_context.current_state == ReportStates.WAITING_REPORT_TYPE:
                    await self._show_report_type_selection(update, report_context)
                elif report_context.current_state == ReportStates.WAITING_PERIOD_TYPE:
                    await self._show_period_selection(update, report_context)

                return report_context.current_state.value

            await self.cancel(update, context)
            return ConversationHandler.END

        except Exception as e:
            logger.error(f"❌ Ошибка при возврате: {e}")
            await self.cancel(update, context)
            return ConversationHandler.END

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отмена процесса создания отчета"""
        user = update.effective_user

        # Очищаем контекст
        if 'report_context' in context.user_data:
            del context.user_data['report_context']

        await update.message.reply_text(
            "❌ Создание отчета отменено.",
            reply_markup=self.keyboard.get_for_user(user.id)
        )

        logger.info(f"❌ Пользователь {user.id} отменил создание отчета")

        return ConversationHandler.END

    async def _show_report_type_selection(self, update: Update, context: ReportContext):
        """Показать выбор типа отчета"""
        available_types = get_available_report_types(context.user_role)

        keyboard = []
        for report_type in available_types:
            keyboard.append([
                InlineKeyboardButton(
                    get_report_type_description(report_type),
                    callback_data=f"report_type:{report_type.value}"
                )
            ])

        keyboard.append([InlineKeyboardButton("❌ Отмена", callback_data="cancel")])

        await update.message.reply_text(
            "📊 *Выберите тип отчета:*",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    async def _show_period_selection(self, update: Update, context: ReportContext):
        """Показать выбор периода"""
        keyboard = [
            [InlineKeyboardButton("📅 Сегодня", callback_data="period:today")],
            [InlineKeyboardButton("📅 Вчера", callback_data="period:yesterday")],
            [InlineKeyboardButton("📅 Неделя", callback_data="period:week")],
            [InlineKeyboardButton("📅 Месяц", callback_data="period:month")],
            [InlineKeyboardButton("📅 Произвольный период", callback_data="period:custom")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back"),
             InlineKeyboardButton("❌ Отмена", callback_data="cancel")]
        ]

        await update.callback_query.edit_message_text(
            "📅 *Выберите период для отчета:*",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    async def _show_car_selection(self, update: Update, context: ReportContext):
        """Показать выбор автомобиля"""
        try:
            cars_query: GetCarsQuery = container.queries.get_cars_query()
            cars = await cars_query.get_available_numbers()

            if not cars:
                await update.callback_query.edit_message_text(
                    "❌ Нет доступных автомобилей для отчета.",
                    reply_markup=self.keyboard.get_for_user(context.user_id)
                )
                return ConversationHandler.END

            keyboard = []
            for i in range(0, len(cars), 2):
                row = []
                if i < len(cars):
                    row.append(InlineKeyboardButton(cars[i], callback_data=f"car_select:{cars[i]}"))
                if i + 1 < len(cars):
                    row.append(InlineKeyboardButton(cars[i + 1], callback_data=f"car_select:{cars[i + 1]}"))
                keyboard.append(row)

            keyboard.append([
                InlineKeyboardButton("🔙 Назад", callback_data="back"),
                InlineKeyboardButton("❌ Отмена", callback_data="cancel")
            ])

            await update.callback_query.edit_message_text(
                "🚗 *Выберите автомобиль для отчета:*",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logger.error(f"❌ Ошибка при выборе автомобиля: {e}")
            await update.callback_query.edit_message_text(
                "❌ Ошибка при загрузке списка автомобилей.",
                reply_markup=self.keyboard.get_for_user(context.user_id)
            )

    async def _generate_report(self, update: Update, context: ReportContext):
        """Генерация и отображение отчета"""
        try:
            # TODO: Реализовать генерацию различных типов отчетов
            # Временная заглушка с базовой статистикой

            query: GetUserRecordsQuery = container.queries.get_user_records_query()

            # Определяем параметры фильтрации
            date_from, date_to = self._calculate_date_range(context.filters)

            records = await query.execute(
                user_id=context.user_id,
                date_from=date_from,
                date_to=date_to,
                car_number=context.filters.car_number
            )

            if not records:
                await self._send_no_data_message(update, context)
                return

            report_text = self._format_extended_report(records, context.filters)

            if hasattr(update, 'callback_query'):
                await update.callback_query.edit_message_text(
                    report_text,
                    parse_mode="Markdown"
                )
            else:
                await update.message.reply_text(
                    report_text,
                    parse_mode="Markdown",
                    reply_markup=self.keyboard.get_for_user(context.user_id)
                )

            logger.info(f"✅ Сгенерирован отчет для пользователя {context.user_id}")

        except Exception as e:
            logger.error(f"❌ Ошибка при генерации отчета: {e}")
            error_text = "❌ Произошла ошибка при генерации отчета."

            if hasattr(update, 'callback_query'):
                await update.callback_query.edit_message_text(error_text)
            else:
                await update.message.reply_text(error_text)

    def _calculate_date_range(self, filters: ReportFilters) -> tuple:
        """Вычисление диапазона дат на основе фильтров"""
        today = date.today()

        if filters.period_type == PeriodType.TODAY:
            return today, today

        if filters.period_type == PeriodType.YESTERDAY:
            yesterday = today - timedelta(days=1)
            return yesterday, yesterday

        if filters.period_type == PeriodType.WEEK:
            week_ago = today - timedelta(days=7)
            return week_ago, today

        if filters.period_type == PeriodType.MONTH:
            month_ago = today - timedelta(days=30)
            return month_ago, today

        if filters.period_type == PeriodType.CUSTOM:
            return filters.date_from, filters.date_to

        # По умолчанию - последние 30 дней
        month_ago = today - timedelta(days=30)
        return month_ago, today

    def _format_extended_report(self, records: list, filters: ReportFilters) -> str:
        """Форматирование расширенного отчета"""
        total_liters = sum(record.liters.value for record in records)
        unique_cars = len(set(str(record.car_number) for record in records))  # TODO: set comprehension!
        total_cost = total_liters * 50  # Примерная стоимость (можно вынести в настройки)

        report_type_desc = get_report_type_description(filters.report_type)
        period_desc = filters.get_period_description()

        report_text = f"📊 *{report_type_desc}* {period_desc}\n\n"
        report_text += "*Общая статистика:*\n"
        report_text += f"⛽ Всего литров: {total_liters:.1f} л\n"
        report_text += f"💰 Примерная стоимость: {total_cost:.0f} руб\n"
        report_text += f"🚗 Уникальных авто: {unique_cars}\n"
        report_text += f"📝 Всего заправок: {len(records)}\n\n"

        if filters.car_number:
            report_text += f"*Автомобиль:* {filters.car_number}\n\n"

        # Топ 5 самых частых автомобилей
        car_stats = {}
        for record in records:
            car_num = str(record.car_number)
            car_stats[car_num] = car_stats.get(car_num, 0) + record.liters.value

        if car_stats:
            report_text += "*Топ автомобилей:*\n"
            sorted_cars = sorted(car_stats.items(), key=lambda x: x[1], reverse=True)[:5]
            for i, (car_num, liters) in enumerate(sorted_cars, 1):
                report_text += f"{i}. {car_num} - {liters:.1f} л\n"

        return report_text

    async def _send_no_data_message(self, update: Update, context: ReportContext):
        """Отправка сообщения об отсутствии данных"""
        message = "📭 *Данные не найдены*\n\n"
        message += "За выбранный период и параметры нет данных о заправках."

        if hasattr(update, 'callback_query'):
            await update.callback_query.edit_message_text(
                message,
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text(
                message,
                parse_mode="Markdown",
                reply_markup=self.keyboard.get_for_user(context.user_id)
            )

    async def _show_recent_history(self, update: Update, user_id: int):
        """Показать последние записи о заправках"""
        query: GetUserRecordsQuery = container.queries.get_user_records_query()

        # Получаем последние 10 записей
        records = await query.execute(
            user_id=user_id,
            limit=10
        )

        if not records:
            await update.message.reply_text(
                "📝 У вас пока нет записей о заправках.",
                reply_markup=self.keyboard.get_for_user(user_id)
            )
            return

        # Формируем сообщение с историей
        history_text = "📋 *Последние заправки:*\n\n"

        for i, record in enumerate(records, 1):
            history_text += (
                f"*{i}. {record.timestamp.strftime('%d.%m.%Y %H:%M')}*\n"
                f"🚗 {str(record.car_number)} → {float(record.liters.value):.1f} л\n\n"
            )

        # Добавляем общую статистику
        total_liters = sum(record.liters.value for record in records)
        unique_cars = len(set(str(record.car_number) for record in records))  # TODO: set comprehension!

        history_text += (
            f"*Итого за период:*\n"
            f"⛽ Всего литров: {total_liters:.1f} л\n"
            f"🚗 Уникальных авто: {unique_cars}\n"
            f"📝 Всего заправок: {len(records)}"
        )

        await update.message.reply_text(
            history_text,
            parse_mode="Markdown",
            reply_markup=self.keyboard.get_for_user(user_id)
        )

    async def _show_user_statistics(self, update: Update, user_id: int):
        """Показать статистику пользователя"""
        query: GetUserRecordsQuery = container.queries.get_user_records_query()

        # Получаем статистику за разные периоды
        today_stats = await query.get_user_statistics(user_id, period_days=1)
        week_stats = await query.get_user_statistics(user_id, period_days=7)
        month_stats = await query.get_user_statistics(user_id, period_days=30)

        # Формируем сообщение со статистикой
        stats_text = "📊 *Статистика заправок*\n\n"

        stats_text += "*За сегодня:*\n"
        stats_text += self._format_stats(today_stats)

        stats_text += "\n*За неделю:*\n"
        stats_text += self._format_stats(week_stats)

        stats_text += "\n*За месяц:*\n"
        stats_text += self._format_stats(month_stats)

        await update.message.reply_text(
            stats_text,
            parse_mode="Markdown",
            reply_markup=self.keyboard.get_for_user(user_id)
        )

    def _format_stats(self, stats: dict) -> str:
        """Форматирование статистики для отображения"""
        return (
            f"⛽ {stats['total_liters']:.1f} л | "
            f"🚗 {stats['unique_cars']} авто | "
            f"📝 {stats['total_refuels']} запр.\n"
        )
