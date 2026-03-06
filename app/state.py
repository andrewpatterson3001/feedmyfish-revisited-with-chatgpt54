from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from threading import Lock
from typing import List, Optional

from .models import FeedResult


@dataclass
class AppState:
    total_feeds: int = 0
    last_feed_at: Optional[datetime] = None
    feed_history: List[FeedResult] = field(default_factory=list)
    lock: Lock = field(default_factory=Lock)

    def record_feed(self, result: FeedResult) -> None:
        with self.lock:
            self.total_feeds += 1
            self.last_feed_at = result.timestamp
            self.feed_history.insert(0, result)
            self.feed_history = self.feed_history[:20]


app_state = AppState()
