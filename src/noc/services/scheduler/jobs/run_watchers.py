# ----------------------------------------------------------------------
# Watcher Job
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from typing import Protocol, cast

# NOC modules
from noc.core.scheduler.periodicjob import PeriodicJob
from noc.core.watchers.types import ObjectEffect, WatchItem
from noc.models import get_model


class _Watched(Protocol):
    def touch_watch(
        self,
        effect: ObjectEffect | None = None,
        is_avail: bool = False,
        dry_run: bool = True,
    ) -> list[WatchItem]: ...

    def stop_watch(
        self,
        effect: ObjectEffect,
        key: str | None = None,
        remote_system: str | None = None,
        stop_effect: bool = False,
        dry_run: bool = False,
    ) -> None: ...


class _WatchedMeta(Protocol):
    @classmethod
    def get_min_wait_ts(cls) -> dt.datetime | None: ...


WAIT_DEFAULT_INTERVAL_SEC = 180
MIN_NEXT_SHIFT_SEC = 30


class RunWatchersJob(PeriodicJob):
    def handler(self, **kwargs) -> None:
        model = get_model(self.attrs[self.ATTR_KEY])
        now = dt.datetime.now().replace(microsecond=0)
        self.logger.info("[%s] Run watcher", model)
        num, actions, stopped = 0, 0, 0
        for svc in model.objects.filter(watcher_wait_ts__lte=now):
            svc = cast("_Watched", svc)
            num += 1
            for w in svc.touch_watch():
                a = w.get_action()
                self.logger.debug("[%s] Touch Watch: %s / Action: %s", svc, w, a)
                if not a or not a.is_supported(svc):
                    continue
                # Send to Worker
                a.run_action(svc, w.key or "", w.args or {})
                actions += 1
                if w.once:
                    stopped += 1
                    svc.stop_watch(w.effect, w.key, remote_system=w.remote_system)
                # Clean After
            # Bulk ?
        # Clean cache
        if num:
            self.logger.info(
                "[%s] Processed: %s, Action: %s, Stopeed: %s", model, num, actions, stopped
            )

    def can_run(self) -> bool:
        return True

    def get_next_timestamp(self, interval, offset: float = 0.0, ts=None):
        """
        Returns next repeat interval
        """
        model = get_model(self.attrs[self.ATTR_KEY])

        now = dt.datetime.now().replace(microsecond=0)
        next_ts = cast("_WatchedMeta", model).get_min_wait_ts()
        if not next_ts:
            next_ts = now + dt.timedelta(seconds=WAIT_DEFAULT_INTERVAL_SEC)
        elif next_ts <= now:
            next_ts = now + dt.timedelta(seconds=MIN_NEXT_SHIFT_SEC)
        self.logger.debug("Schedule next Maintenance watcher TS: %s", next_ts)
        return next_ts
