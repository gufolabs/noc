# ----------------------------------------------------------------------
# Sequence Job Class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import threading

# NOC modules
from noc.config import config
from noc.core.scheduler.job import Job

RETRY_TIMEOUT = config.escalator.retry_timeout
# @fixme have to be checked
RETRY_DELTA = 60 / max(config.escalator.tt_escalation_limit - 1, 1)
ESCALATION_CHECk_CLOSE_DELAY = 30

retry_lock = threading.Lock()
next_retry = dt.datetime.now()


class SequenceJob(Job):
    def __init__(self, job, attrs) -> None:
        super().__init__(job, attrs)
        self.error: str | None = None

    def schedule_next(self, status) -> None:
        # Get next run
        if status == self.E_EXCEPTION:
            ts = dt.datetime.now() + dt.timedelta(seconds=60)
            self.scheduler.postpone_job(self.attrs[self.ATTR_ID])
        else:
            ts = self.object.get_next() if self.object is not None else None
        # Error
        if not ts:
            # Remove disabled job
            self.remove_job()
            return
        if self.error:
            error_ts = self.get_next_error_timestamp()
            ts = min(ts, error_ts)
        self.scheduler.set_next_run(
            self.attrs[self.ATTR_ID], status=status, ts=ts, duration=self.duration
        )

    def set_temp_error(self, msg: str) -> None:
        """
        Set temporary error on execute

        Args:
            msg: Error description
        """
        self.error = msg

    def get_next_error_timestamp(self, delay: int | None = None) -> dt.datetime:
        """
        Reschedule current job and stop escalation

        Args:
            delay:
        """
        global next_retry

        self.logger.info("Retry after %ss: %s", delay, self.error)
        now = dt.datetime.now()
        if delay:
            return now + dt.timedelta(seconds=delay)
        retry = now + dt.timedelta(seconds=RETRY_TIMEOUT)
        with retry_lock:
            retry = max(retry, next_retry)
            next_retry = retry + dt.timedelta(seconds=RETRY_DELTA)
        return retry
