from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FeedRequest(BaseModel):
    steps: int = Field(gt=0, le=100000)
    source: str = 'manual'


class FeedResult(BaseModel):
    success: bool
    message: str
    steps: int
    timestamp: datetime
    source: str
    revolutions: float


class HealthResponse(BaseModel):
    status: str
    gpio_enabled: bool
    last_feed_at: Optional[datetime] = None
    total_feeds: int = 0
