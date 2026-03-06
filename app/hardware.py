from __future__ import annotations

import logging
import time
from datetime import datetime
from typing import Iterable, List

from .models import FeedResult
from .settings import settings

logger = logging.getLogger(__name__)

try:
    import RPi.GPIO as GPIO  # type: ignore
except Exception:  # pragma: no cover - Pi-specific import
    GPIO = None


class StepperMotorController:
    def __init__(self) -> None:
        self.pins: List[int] = [
            settings.stepper_pin_1,
            settings.stepper_pin_2,
            settings.stepper_pin_3,
            settings.stepper_pin_4,
        ]
        self.sequence: List[List[int]] = [
            [1, 0, 0, 1],
            [1, 0, 0, 0],
            [1, 1, 0, 0],
            [0, 1, 0, 0],
            [0, 1, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 1, 1],
            [0, 0, 0, 1],
        ]
        self.gpio_ready = False

    def initialize(self) -> None:
        if not settings.gpio_enabled:
            logger.info('GPIO disabled. Running in simulation mode.')
            return
        if GPIO is None:
            raise RuntimeError('RPi.GPIO is not available. Install on Raspberry Pi or disable GPIO.')

        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        for pin in self.pins:
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, False)
        self.gpio_ready = True
        logger.info('GPIO initialized for pins: %s', self.pins)

    def cleanup(self) -> None:
        if settings.gpio_enabled and GPIO is not None and self.gpio_ready:
            for pin in self.pins:
                GPIO.output(pin, False)
            GPIO.cleanup()
            self.gpio_ready = False
            logger.info('GPIO cleaned up.')

    def _apply_step(self, step: Iterable[int]) -> None:
        if not settings.gpio_enabled:
            return
        if GPIO is None or not self.gpio_ready:
            raise RuntimeError('GPIO requested but not initialized.')
        for pin, value in zip(self.pins, step):
            GPIO.output(pin, value)

    def feed(self, *, steps: int, source: str) -> FeedResult:
        if steps <= 0:
            raise ValueError('steps must be positive')

        logger.info('Feed requested. steps=%s source=%s gpio_enabled=%s', steps, source, settings.gpio_enabled)
        started_at = datetime.now()

        if settings.gpio_enabled:
            for _ in range(steps):
                for step in self.sequence:
                    self._apply_step(step)
                    time.sleep(settings.step_delay_seconds)
            for pin in self.pins:
                GPIO.output(pin, False)
        else:
            simulated_seconds = min(steps * settings.step_delay_seconds / 20, 2.0)
            time.sleep(simulated_seconds)

        return FeedResult(
            success=True,
            message='Feed completed successfully.',
            steps=steps,
            timestamp=started_at,
            source=source,
            revolutions=round(steps / settings.steps_per_revolution, 2),
        )


motor_controller = StepperMotorController()
