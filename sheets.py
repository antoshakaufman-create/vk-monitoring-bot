"""Интеграция с Google Sheets через gspread."""
import json
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from typing import Any

import config

_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

_EVENTS_SHEET = "События"
_SUMMARY_SHEET = "Сводки"

_EVENTS_HEADERS = [
    "дата_время", "тип_события", "id_отправителя", "имя_отправителя",
    "id_объекта", "id_поста", "текст",
    "тональность", "темы", "резюме_ai",
]
_SUMMARY_HEADERS = [
    "дата_время", "начало_периода", "конец_периода", "кол_во_событий", "сводка",
]


def _get_client() -> gspread.Client:
    if config.GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT:
        info = json.loads(config.GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT)
        creds = Credentials.from_service_account_info(info, scopes=_SCOPES)
    else:
        creds = Credentials.from_service_account_file(
            config.GOOGLE_SERVICE_ACCOUNT_JSON, scopes=_SCOPES
        )
    return gspread.authorize(creds)


def _ensure_sheet(spreadsheet: gspread.Spreadsheet, title: str, headers: list[str]) -> gspread.Worksheet:
    try:
        ws = spreadsheet.worksheet(title)
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title=title, rows=1000, cols=len(headers))
        ws.append_row(headers, value_input_option="RAW")
    return ws


def append_event(row: dict[str, Any]) -> None:
    client = _get_client()
    spreadsheet = client.open_by_key(config.SPREADSHEET_ID)
    ws = _ensure_sheet(spreadsheet, _EVENTS_SHEET, _EVENTS_HEADERS)
    ws.append_row(
        [row.get(h, "") for h in _EVENTS_HEADERS],
        value_input_option="USER_ENTERED",
    )


def append_summary(period_start: str, period_end: str, item_count: int, summary: str) -> None:
    client = _get_client()
    spreadsheet = client.open_by_key(config.SPREADSHEET_ID)
    ws = _ensure_sheet(spreadsheet, _SUMMARY_SHEET, _SUMMARY_HEADERS)
    ws.append_row(
        [datetime.utcnow().isoformat(), period_start, period_end, item_count, summary],
        value_input_option="USER_ENTERED",
    )


def get_recent_events(n: int = 200) -> list[dict[str, Any]]:
    """Возвращает последние *n* строк событий в виде списка словарей (для пакетного резюмирования)."""
    client = _get_client()
    spreadsheet = client.open_by_key(config.SPREADSHEET_ID)
    ws = _ensure_sheet(spreadsheet, _EVENTS_SHEET, _EVENTS_HEADERS)
    records = ws.get_all_records()
    return records[-n:] if len(records) > n else records
