# ---------------------------------------------------------------------
# ReportSubscription model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import logging
import time
from pathlib import Path

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, DateTimeField, StringField

# NOC modules
from noc.aaa.models.user import User
from noc.core.debug import error_report
from noc.core.model.decorator import on_delete, on_save
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField
from noc.core.scheduler.job import Job
from noc.main.models.notificationgroup import NotificationGroup
from noc.services.web.base.site import site

logger = logging.getLogger(__name__)


@on_save
@on_delete
class ReportSubscription(ModelIdMixin, Document):
    meta = {"collection": "reportsubscriptions", "strict": False, "auto_create_index": False}
    _model_id = "main.ReportSubscription"

    # File name without extension
    file_name = StringField(unique=True)
    # Subscription is active
    is_active = BooleanField(default=True)
    # email subject
    subject = StringField()
    # Run report as user
    run_as = ForeignKeyField(User)
    # Send result to notification group
    # If empty, only file will be written
    notification_group: NotificationGroup = ForeignKeyField(NotificationGroup)
    # Predefined report id
    # <app id>:<variant>
    report = StringField()
    last_status = BooleanField(default=False)
    last_run = DateTimeField()

    PREFIX = "var/reports"
    JCLS = "noc.main.models.reportsubscription.ReportJob"

    class RequestStub:
        def __init__(self, user) -> None:
            self.user = user

    @classmethod
    def send_reports(cls) -> None:
        """
        Calculate and send all reports for today
        """
        subscriptions = list(ReportSubscription.objects.filter(is_active=True))
        for s in subscriptions:
            if s.can_run():
                try:
                    path = s.build_report()
                except Exception:
                    path = None
                    error_report()
                s.update_status(bool(path))
                if path and s.notification_group:
                    s.send_report(path)

    def update_status(self, status) -> None:
        self._get_collection().update_one(
            {"_id": self.id}, {"$set": {"last_status": status, "last_run": dt.datetime.now()}}
        )

    def can_run(self) -> bool:
        """
        Check report must be built today
        """
        return True

    def build_report(self):
        """
        Generate report
        """
        t0 = time.time()
        logger.info("[%s] Building report", self.file_name)
        app_id, variant = self.report.split(":")
        if app_id not in site.apps:
            logger.error("[%s] Invalid application %s. Skipping", self.file_name, app_id)
            return None
        # Check file can be written
        today = dt.date.today()
        dirname = (
            Path(self.PREFIX)
            / f"{int(today.year):04}"
            / f"{int(today.month):02}"
            / f"{int(today.day):02}"
        )
        if not dirname.exists():
            try:
                dirname.mkdir(parents=True)
            except OSError as e:
                logger.error("[%s] Failed to create directory %s: %s", self.file_name, dirname, e)
                return None
        path = dirname / self.file_name
        app = site.apps[app_id]
        args = app.get_predefined_args(variant)
        request = self.RequestStub(user=self.run_as)
        report = app.get_data(request, **args)
        data = report.to_csv()
        logger.info("[%s] Writing file %s", self.file_name, path)
        with path.open("w") as f:
            f.write(data)
        delta = time.time() - t0
        logger.info("[%s] Done in %.2fs (%d bytes)", self.file_name, delta, len(data))
        return path

    def send_report(self, path) -> None:
        addresses = [r.contact for r in self.notification_group.members if r.method == "mail"]
        with path.open() as f:
            data = f.read()
        for a in addresses:
            logger.info("[%s] Sending to %s", self.file_name, a)
            nf = NotificationGroup()
            nf.send_notification(
                "mail",
                a,
                self.subject,
                "",
                attachments=[{"filename": self.file_name, "data": data}],
            )

    def on_save(self) -> None:
        if self.has_subscriptions():
            self.submit_job()
        else:
            self.remove_job()

    def on_delete(self) -> None:
        if not self.has_subscriptions():
            self.remove_job()

    @classmethod
    def has_subscriptions(cls):
        return ReportSubscription.objects.filter(is_active=True).count() > 0

    def submit_job(self) -> None:
        logger.info("Submitting job")
        Job.submit("scheduler", self.JCLS)

    def remove_job(self) -> None:
        logger.info("Removing job")
        Job.remove("scheduler", self.JCLS)


class ReportJob(Job):
    name = "daily"
    HOUR = 1  # @todo: Configurable

    def handler(self, **kwargs) -> None:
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
