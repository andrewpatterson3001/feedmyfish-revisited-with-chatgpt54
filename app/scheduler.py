from __future__ import annotations

import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from .hardware import motor_controller
from .settings import settings
from .state import app_state

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone=ZoneInfo(settings.timezone))


def scheduled_feed_job(*, steps: int, schedule_name: str) -> None:
    logger.info('Running scheduled feed: %s', schedule_name)
    result = motor_controller.feed(steps=steps, source=f'schedule:{schedule_name}')
    app_state.record_feed(result)


def start_scheduler() -> None:
    for schedule in settings.feed_schedules:
        if not schedule.enabled:
            continue

        scheduler.add_job(
            scheduled_feed_job,
            CronTrigger(hour=schedule.hour, minute=schedule.minute, timezone=ZoneInfo(settings.timezone)),
            kwargs={'steps': schedule.steps, 'schedule_name': schedule.name},
            id=f"feed_{schedule.name.lower().replace(' ', '_')}",
            replace_existing=True,
        )
        logger.info(
            'Registered schedule %s at %02d:%02d with %s steps',
            schedule.name,
            schedule.hour,
            schedule.minute,
            schedule.steps,
        )

    scheduler.start()
    logger.info('Scheduler started.')


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info('Scheduler stopped.')
