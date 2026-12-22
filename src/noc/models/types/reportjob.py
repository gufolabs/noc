# ---------------------------------------------------------------------
# ReportJob
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.scheduler.job import Job
from noc.services.web.base.site import site


class ReportJob(Job):
    name = "daily"
    HOUR = 1  # @todo: Configurable

    def handler(self, **kwargs) -> None:
        # NOC modules
        from noc.models.reportsubscription import ReportSubscription

        site.autodiscover()
        ReportSubscription.send_reports()

    def dereference(self) -> bool:
        return True

    def schedule_next(self, status) -> None:
        ts = dt.date.today() + dt.timedelta(days=1)
        ts = dt.datetime.combine(ts, dt.time(hour=self.HOUR))
        self.scheduler.set_next_run(
            self.attrs[self.ATTR_ID], status=status, ts=ts, duration=self.duration
        )
