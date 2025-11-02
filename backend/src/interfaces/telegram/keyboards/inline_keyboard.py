# src/interfaces/telegram/keyboards/inline_keyboard.py

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


class InlineKeyboard:
    """Класс для inline-клавиатур"""

    @staticmethod
    def get_edit_record_keyboard(record_id: int) -> InlineKeyboardMarkup:
        """Клавиатура для редактирования записи"""
        return InlineKeyboardMarkup([[
            InlineKeyboardButton("✏️ Редактировать", callback_data=f"edit:{record_id}"),
            InlineKeyboardButton("🗑️ Удалить", callback_data=f"delete:{record_id}")
        ]])

    @staticmethod
    def get_confirmation_keyboard(record_id: int) -> InlineKeyboardMarkup:
        """Клавиатура подтверждения удаления"""
        return InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Да", callback_data=f"confirm_delete:{record_id}"),
            InlineKeyboardButton("❌ Нет", callback_data="cancel_delete")
        ]])

    @staticmethod
    def get_pagination_keyboard(
        current_page: int,
        total_pages: int,
        prefix: str = "page"
    ) -> InlineKeyboardMarkup:
        """Клавиатура для пагинации"""
        buttons = []

        # Кнопки навигации
        if current_page > 1:
            buttons.append(InlineKeyboardButton("⬅️ Назад", callback_data=f"{prefix}:{current_page - 1}"))

        buttons.append(InlineKeyboardButton(f"{current_page}/{total_pages}", callback_data="current_page"))

        if current_page < total_pages:
            buttons.append(InlineKeyboardButton("Вперед ➡️", callback_data=f"{prefix}:{current_page + 1}"))

        return InlineKeyboardMarkup([buttons])

    @staticmethod
    def get_date_selection_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для выбора периода"""
        return InlineKeyboardMarkup([[
            InlineKeyboardButton("📅 Сегодня", callback_data="period:today"),
            InlineKeyboardButton("📅 Неделя", callback_data="period:week"),
            InlineKeyboardButton("📅 Месяц", callback_data="period:month")
        ], [
            InlineKeyboardButton("📅 Произвольный", callback_data="period:custom")
        ]])

    @staticmethod
    def get_car_selection_keyboard(car_numbers: list[str]) -> InlineKeyboardMarkup:
        """Клавиатура для выбора автомобиля"""
        buttons = []
        # Создаем кнопки для первых 8 автомобилей
        for i in range(0, min(len(car_numbers), 8), 2):
            row = []
            if i < len(car_numbers):
                row.append(InlineKeyboardButton(
                    car_numbers[i],
                    callback_data=f"car:{car_numbers[i]}"
                ))
            if i + 1 < len(car_numbers):
                row.append(InlineKeyboardButton(
                    car_numbers[i + 1],
                    callback_data=f"car:{car_numbers[i + 1]}"
                ))
            buttons.append(row)

        return InlineKeyboardMarkup(buttons)
