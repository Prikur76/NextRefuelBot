# src/interfaces/telegram/keyboards/main_keyboard.py


from telegram import KeyboardButton, ReplyKeyboardMarkup


class MainKeyboard:
    """Класс для главной клавиатуры бота"""

    def __init__(self):
        self._keyboards = {}

    def get_for_role(self, role: str) -> ReplyKeyboardMarkup:
        """Получение клавиатуры для конкретной роли"""
        if role in self._keyboards:
            return self._keyboards[role]

        keyboard = self._create_keyboard_for_role(role)
        self._keyboards[role] = keyboard
        return keyboard

    def get_for_user(self, user_id: int) -> ReplyKeyboardMarkup:
        """Получение клавиатуры для пользователя (заглушка)"""
        # В реальной реализации здесь нужно получить роль пользователя из БД
        return self.get_for_role("staff")

    def _create_keyboard_for_role(self, role: str) -> ReplyKeyboardMarkup:
        """Создание клавиатуры для конкретной роли"""
        base_buttons = [
            [KeyboardButton("⛽ Ввести заправку"), KeyboardButton("📋 История")],
        ]

        roles = ["main", "zonal", "regional"]
        if role in roles:
            # Администраторы видят дополнительные кнопки
            base_buttons.append([
                KeyboardButton("📊 Мои отчёты"),
                KeyboardButton("🛠️ Админка")
            ])
        else:
            # Обычные пользователи
            base_buttons.append([KeyboardButton("📊 Мои отчёты")])

        # Кнопка помощи всегда внизу
        base_buttons.append([KeyboardButton("ℹ️ Помощь")])

        return ReplyKeyboardMarkup(
            keyboard=base_buttons,
            resize_keyboard=True,
            one_time_keyboard=False,
            input_field_placeholder="Выберите действие..."
        )

    def get_admin_keyboard(self) -> ReplyKeyboardMarkup:
        """Клавиатура для админ-панели"""
        admin_buttons = [
            [KeyboardButton("👥 Управление пользователями")],
            [KeyboardButton("🚗 Управление автомобилями")],
            [KeyboardButton("📈 Общая статистика")],
            [KeyboardButton("🔄 Синхронизация")],
            [KeyboardButton("🔙 Назад в меню")]
        ]

        return ReplyKeyboardMarkup(
            keyboard=admin_buttons,
            resize_keyboard=True,
            one_time_keyboard=False
        )

    def get_minimal_keyboard(self) -> ReplyKeyboardMarkup:
        """Минимальная клавиатура (только основные действия)"""
        minimal_buttons = [
            [KeyboardButton("⛽ Ввести заправку")],
            [KeyboardButton("📋 История")],
            [KeyboardButton("ℹ️ Помощь")]
        ]

        return ReplyKeyboardMarkup(
            keyboard=minimal_buttons,
            resize_keyboard=True,
            one_time_keyboard=False
        )

    def get_extended_report_keyboard(self) -> ReplyKeyboardMarkup:
        """Клавиатура для расширенных отчетов"""
        report_buttons = [
            [KeyboardButton("📊 Личная статистика"), KeyboardButton("📅 Отчет за период")],
            [KeyboardButton("🚗 Отчет по автомобилю"), KeyboardButton("🏢 Региональный отчет")],
            [KeyboardButton("🔙 Назад в меню"), KeyboardButton("❌ Отмена")]
        ]

        return ReplyKeyboardMarkup(
            keyboard=report_buttons,
            resize_keyboard=True,
            one_time_keyboard=True
        )
