"""
Задача периодического пакетного резюмирования.
Запускается каждые SUMMARY_INTERVAL_MINUTES минут и записывает строку сводки в Google Sheets.
"""
import logging
from datetime import datetime, timezone, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

import config
import sheets
import ai

logger = logging.getLogger("scheduler")

_last_summary_time: datetime = datetime.now(timezone.utc)


def _run_summary() -> None:
    global _last_summary_time
    now = datetime.now(timezone.utc)
    period_start = _last_summary_time.isoformat()
    period_end = now.isoformat()

    events = sheets.get_recent_events(n=500)
    if not events:
        logger.info("Событий за период не найдено.")
        _last_summary_time = now
        return

    summary = ai.summarise_batch(events, period_start, period_end)
    sheets.append_summary(period_start, period_end, len(events), summary)
    logger.info("Сводка записана: %d событий (%s → %s)", len(events), period_start, period_end)
    _last_summary_time = now


def start() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(
        _run_summary,
        "interval",
        minutes=config.SUMMARY_INTERVAL_MINUTES,
        id="batch_summary",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Планировщик запущен — резюмирование каждые %d мин.", config.SUMMARY_INTERVAL_MINUTES)
    return scheduler
