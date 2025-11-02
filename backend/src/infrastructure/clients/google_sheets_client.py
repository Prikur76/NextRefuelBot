# src/infrastructure/clients/google_sheets_client.py

from collections.abc import Sequence

import gspread
from google.oauth2.service_account import Credentials
from gspread import Worksheet
from gspread.exceptions import APIError

from core.config.settings import settings


class GoogleSheetsClient:
    """Клиент для работы с Google Sheets"""

    def __init__(self, spreadsheet_id: str | None = None):
        self._creds_path = settings.gsheet.credentials_json_path
        self.spreadsheet_id = spreadsheet_id or settings.gsheet.spreadsheet_id
        self._client = None

        if not self._creds_path:
            raise RuntimeError("Google Sheets credentials not configured")
        if not self.spreadsheet_id:
            raise RuntimeError("Google Sheets spreadsheet id not configured")

    def _authorize(self) -> None:
        """Авторизация в Google Sheets"""
        if self._client:
            return

        try:
            scopes = ["https://www.googleapis.com/auth/spreadsheets"]
            creds = Credentials.from_service_account_file(self._creds_path, scopes=scopes)
            self._client = gspread.authorize(creds)
        except Exception as e:
            raise RuntimeError(f"Ошибка авторизации Google Sheets: {e}")

    def _get_worksheet(self, sheet_name: str) -> Worksheet:
        """Получение рабочего листа"""
        self._authorize()

        try:
            spreadsheet = self._client.open_by_key(self.spreadsheet_id)
            return spreadsheet.worksheet(sheet_name)
        except APIError as e:
            raise RuntimeError(f"Ошибка доступа к таблице: {e}")

    async def append_row(self, sheet_name: str, row: Sequence, **kwargs) -> None:
        """Добавление строки в указанный лист"""
        try:
            worksheet = self._get_worksheet(sheet_name)
            worksheet.append_row(list(row), **kwargs)
        except Exception as e:
            raise RuntimeError(f"Ошибка добавления строки: {e}")

    async def batch_append_rows(self, sheet_name: str, rows: list[Sequence]) -> None:
        """Пакетное добавление строк"""
        try:
            worksheet = self._get_worksheet(sheet_name)

            for row in rows:
                worksheet.append_row(list(row))
        except Exception as e:
            raise RuntimeError(f"Ошибка пакетного добавления строк: {e}")

    async def clear_sheet(self, sheet_name: str) -> None:
        """Очистка листа"""
        try:
            worksheet = self._get_worksheet(sheet_name)
            worksheet.clear()
        except Exception as e:
            raise RuntimeError(f"Ошибка очистки листа: {e}")

    async def get_all_records(self, sheet_name: str) -> list[dict]:
        """Получение всех записей с листа"""
        try:
            worksheet = self._get_worksheet(sheet_name)
            return worksheet.get_all_records()
        except Exception as e:
            raise RuntimeError(f"Ошибка получения записей: {e}")
