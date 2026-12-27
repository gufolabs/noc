# ----------------------------------------------------------------------
# Cron Job Class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.scheduler.periodicjob import PeriodicJob
from noc.models.crontab import CronTab


class CronJob(PeriodicJob):
    model = CronTab

    def handler(self, **kwargs) -> None:
        assert self.object is not None
        self.object.run()

    def schedule_next(self, status) -> None:
        assert self.object is not None
        # Get next run
        ts = self.object.get_next()
        if not ts:
            # Remove disabled job
            self.remove_job()
            return
        self.scheduler.set_next_run(
            self.attrs[self.ATTR_ID], status=status, ts=ts, duration=self.duration
        )
