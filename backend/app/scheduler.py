"""APScheduler daily 8:00 AM cron scheduler for Fusion Pulse morning briefings."""

from __future__ import annotations

import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import get_settings
from app.database import SessionLocal
from app.pipeline import create_and_start_run

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler | None = None


def _scheduled_briefing_job() -> None:
    settings = get_settings()
    mode = "mock" if settings.mock_mode else "live"
    logger.info("Starting scheduled daily Fusion Pulse briefing (mode=%s)", mode)
    with SessionLocal() as db:
        create_and_start_run(db, mode=mode, run_sync=True)


def start_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler and _scheduler.running:
        return _scheduler

    settings = get_settings()
    try:
        tz = ZoneInfo(settings.timezone)
    except Exception:
        logger.warning("Invalid TIMEZONE '%s'; falling back to UTC.", settings.timezone)
        tz = ZoneInfo("UTC")

    _scheduler = BackgroundScheduler(timezone=tz)
    daily_trigger = CronTrigger(hour=settings.cron_hour, minute=settings.cron_minute, timezone=tz)
    _scheduler.add_job(
        _scheduled_briefing_job,
        trigger=daily_trigger,
        id="daily_fusion_pulse_briefing",
        replace_existing=True,
        misfire_grace_time=3600,
    )

    weekly_trigger = CronTrigger(
        day_of_week=settings.weekly_cron_day,
        hour=settings.weekly_cron_hour,
        minute=settings.weekly_cron_minute,
        timezone=tz,
    )
    _scheduler.add_job(
        _scheduled_briefing_job,
        trigger=weekly_trigger,
        id="weekly_sunday_fusion_pulse_briefing",
        replace_existing=True,
        misfire_grace_time=3600,
    )

    _scheduler.start()
    logger.info(
        "Scheduled Fusion Pulse briefings: daily %02d:%02d and weekly %s %02d:%02d (%s)",
        settings.cron_hour,
        settings.cron_minute,
        settings.weekly_cron_day,
        settings.weekly_cron_hour,
        settings.weekly_cron_minute,
        tz,
    )
    return _scheduler


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        _scheduler = None


def get_next_run_iso() -> str | None:
    if not _scheduler or not _scheduler.running:
        return None
    job = _scheduler.get_job("daily_fusion_pulse_briefing")
    if job and job.next_run_time:
        return job.next_run_time.isoformat()
    return None
