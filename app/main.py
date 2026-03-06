from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .hardware import motor_controller
from .models import FeedRequest, HealthResponse
from .scheduler import start_scheduler, stop_scheduler
from .settings import settings
from .state import app_state

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s [%(name)s] %(message)s',
)


templates = Jinja2Templates(directory='app/templates')


@asynccontextmanager
async def lifespan(_: FastAPI):
    motor_controller.initialize()
    start_scheduler()
    yield
    stop_scheduler()
    motor_controller.cleanup()


app = FastAPI(title=settings.app_name, lifespan=lifespan)


@app.get('/', response_class=HTMLResponse)
def dashboard(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        'index.html',
        {
            'app_name': settings.app_name,
            'gpio_enabled': settings.gpio_enabled,
            'default_feed_steps': settings.default_feed_steps,
            'feed_history': app_state.feed_history,
            'last_feed_at': app_state.last_feed_at,
            'total_feeds': app_state.total_feeds,
            'timezone': settings.timezone,
            'schedules': settings.feed_schedules,
            'now': datetime.now(),
        },
    )


@app.get('/health', response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status='ok',
        gpio_enabled=settings.gpio_enabled,
        last_feed_at=app_state.last_feed_at,
        total_feeds=app_state.total_feeds,
    )


@app.post('/api/feed')
def feed(payload: FeedRequest):
    result = motor_controller.feed(steps=payload.steps, source=payload.source)
    app_state.record_feed(result)
    return result.model_dump()
