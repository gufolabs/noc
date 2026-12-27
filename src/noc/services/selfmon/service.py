#!./bin/python
# ----------------------------------------------------------------------
# metrics service
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import operator
import time
from threading import Thread

# NOC modules
from noc.core.debug import error_report
from noc.core.service.base import BaseService
from noc.core.span import PARENT_SAMPLE, Span
from noc.services.selfmon.collectors.base import collector_loader


class SelfMonService(BaseService):
    name = "selfmon"
    use_mongo = True

    def __init__(self) -> None:
        super().__init__()
        self.collectors = []
        self.runner_thread = None

    async def on_activate(self) -> None:
        self.collectors = []
        for name in collector_loader:
            cls = collector_loader.get(name)
            if cls is not None and cls.is_enabled():
                self.collectors.append(cls(self))
        if not self.collectors:
            self.die("No collectors enabled")
        await self.acquire_lock()
        self.reorder()
        self.runner_thread = Thread(target=self.runner)
        self.runner_thread.daemon = True
        self.runner_thread.start()

    def reorder(self) -> None:
        self.collectors = sorted(self.collectors, key=operator.attrgetter("next_run"))

    def run_round(self) -> None:
        self.logger.info("Running checks")
        now = time.time()
        for c in self.collectors:
            if not c.can_run_at(now):
                break  # Done
            with Span(sample=PARENT_SAMPLE, server="selfmon", service=c.name):
                try:
                    c.run()
                except Exception:
                    error_report()
            c.schedule_next()
        self.reorder()

    def runner(self) -> None:
        """
        Runner thread worker
        """
        self.logger.info("Starting runner thread")
        while True:
            with Span(sample=0, server="selfmon", service="run_round"):
                self.run_round()
            now = time.time()
            delta = self.collectors[0].next_run - now
            if delta > 0:
                self.logger.info("Sleeping %ss", delta)
                time.sleep(delta)
