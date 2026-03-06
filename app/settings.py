from __future__ import annotations

import json
from typing import List

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class FeedSchedule(BaseModel):
    name: str
    hour: int = Field(ge=0, le=23)
    minute: int = Field(ge=0, le=59)
    steps: int = Field(gt=0)
    enabled: bool = True


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = 'Feed My Fish'
    host: str = '0.0.0.0'
    port: int = 8000
    timezone: str = 'America/Los_Angeles'
    gpio_enabled: bool = False

    stepper_pin_1: int = 17
    stepper_pin_2: int = 18
    stepper_pin_3: int = 27
    stepper_pin_4: int = 22
    steps_per_revolution: int = 2048
    default_feed_steps: int = 10240
    step_delay_seconds: float = 0.002

    feed_schedules_json: str = '[]'

    @property
    def feed_schedules(self) -> List[FeedSchedule]:
        raw = json.loads(self.feed_schedules_json)
        return [FeedSchedule.model_validate(item) for item in raw]


settings = Settings()
