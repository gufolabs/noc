# ----------------------------------------------------------------------
# Various ioloop timers
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import asyncio
import math
import random
from collections.abc import Callable, Coroutine
from typing import Any


class PeriodicCallback:
    def __init__(
        self, cb: Callable[[], Coroutine[Any, Any, None]], interval: int, delay: int = 0
    ) -> None:
        """
        This function sets up a timer that will run the coroutine every
        interval miliseconds, starting after delay seconds

        Args:
            cb (Callable): An async callable that takes no arguments
            interval (int): The interval in milliseconds between each call of the callback
            delay (int (optional)): The delay before the first call to the callback, defaults to 0
        """
        self.cb = cb
        self.interval = float(interval) / 1000.0
        self.delay = float(delay) / 1000.0
        self._running = False
        self._timer: asyncio.TimerHandle | None = None
        self._start_time: float | None = None
        self._tasks: set[asyncio.Future[Any]] = set()

    def start(self) -> None:
        self._running = True
        self._schedule_next()

    def stop(self) -> None:
        self._running = False
        if self._timer:
            self._timer.cancel()
            self._timer = None

    def set_interval(self, interval: int) -> None:
        self.interval = float(interval) / 1000.0
        if self._running and self._timer:
            self._timer.cancel()
            self._timer = None
            self._schedule_next()

    def _run(self) -> None:
        self._timer = None
        try:
            task = asyncio.ensure_future(self.cb())
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)
        finally:
            self._schedule_next()

    def _schedule_next(self) -> None:
        loop = asyncio.get_running_loop()
        now = loop.time()
        if self._start_time is None:
            # First run
            when = now + self.delay
            self._start_time = when
        else:
            when = (
                self._start_time
                + (math.floor((now - self._start_time) / self.interval) + 1.0) * self.interval
            )
        self._timer = asyncio.get_running_loop().call_at(when, self._run)


class PeriodicOffsetCallback(PeriodicCallback):
    def __init__(self, cb: Callable[[], Coroutine[Any, Any, None]], interval: int) -> None:
        super().__init__(cb, interval, random.random() * interval)
