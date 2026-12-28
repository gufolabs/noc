# ----------------------------------------------------------------------
# Cron schedules
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
import crontab
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.handler import get_handler
from noc.core.model.decorator import on_delete, on_save
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.scheduler.scheduler import Scheduler


@on_save
@on_delete
class CronTab(ModelIdMixin, Document):
    meta = {"collection": "crontabs", "strict": False, "auto_create_index": False}
    _model_id = "main.CronTab"

    name = StringField(unique=True, required=True)
    is_active = BooleanField(default=True)
    description = StringField()
    # Handler to execute
    handler = StringField()
    # Crontab
    seconds_expr = StringField(default="0")
    minutes_expr = StringField(default="*")
    hours_expr = StringField(default="*")
    days_expr = StringField(default="*")
    months_expr = StringField(default="*")
    weekdays_expr = StringField(default="*")
    years_expr = StringField(default="*")
    # @todo: notification group
    # @todo: log settings

    SCHEDULER = "scheduler"
    JCLS = "noc.services.scheduler.jobs.cron.CronJob"

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        try:
            self.get_entry()
        except ValueError as e:
            msg = f"Invalid crontab expression: {e}"
            raise ValidationError(msg) from e
        if not self.get_handler():
            msg = "Invalid handler"
            raise ValidationError(msg)

    @property
    def crontab_expression(self) -> str:
        """
        Returns crontab expression
        """
        return " ".join(
            [
                self.seconds_expr or "0",
                self.minutes_expr or "*",
                self.hours_expr or "*",
                self.days_expr or "*",
                self.months_expr or "*",
                self.weekdays_expr or "*",
                self.years_expr or "*",
            ]
        )

    def get_entry(self):
        """
        Crontab Entry
        """
        return crontab.CronTab(self.crontab_expression)

    def get_next(self):
        """
        Get next run
        Returns:
            Next datetime or None
        """
        if not self.is_active:
            return None
        entry = self.get_entry()
        delta = entry.next(default_utc=False)
        if not delta:
            return None
        return dt.datetime.now() + dt.timedelta(seconds=delta)

    def get_handler(self):
        """
        Get callable from handler
        """
        return get_handler(self.handler)

    def run(self) -> None:
        """
        Called by scheduler job
        """
        handler = self.get_handler()
        if handler:
            handler()

    @classmethod
    def get_scheduler(cls) -> Scheduler:
        return Scheduler(cls.SCHEDULER)

    def on_save(self) -> None:
        self.ensure_job()

    def on_delete(self) -> None:
        self.is_active = False
        self.ensure_job()

    def ensure_job(self) -> None:
        """
        Create or remove scheduler job
        """
        scheduler = self.get_scheduler()
        if self.is_active:
            ts = self.get_next()
            if ts:
                scheduler.submit(jcls=self.JCLS, key=self.id, ts=ts)
                return
        scheduler.remove_job(jcls=self.JCLS, key=self.id)
