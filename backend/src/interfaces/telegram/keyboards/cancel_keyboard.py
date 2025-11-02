# src/interfaces/telegram/keyboards/cancel_keyboard.py

from telegram import KeyboardButton, ReplyKeyboardMarkup


class CancelKeyboard:
    """Класс для клавиатуры отмены"""

    def __init__(self):
        self._keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton("❌ Отмена")]],
            resize_keyboard=True,
            one_time_keyboard=True
        )

    def get(self) -> ReplyKeyboardMarkup:
        """Получение клавиатуры отмены"""
        return self._keyboard

    def get_with_additional(self, additional_buttons: list) -> ReplyKeyboardMarkup:
        """Получение клавиатуры отмены с дополнительными кнопками"""
        keyboard = [additional_buttons, [KeyboardButton("❌ Отмена")]]
        return ReplyKeyboardMarkup(
            keyboard=keyboard,
            resize_keyboard=True,
            one_time_keyboard=True
        )
