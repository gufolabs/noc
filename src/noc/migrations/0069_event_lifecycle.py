# ----------------------------------------------------------------------
# event lifecycle
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add event lifecycle fields.

    Add event lifecycle support: the status, active_till, close_timestamp and
    root columns to the fm_event table.
    """

    aliases = ["fm.0013_event_lifecycle"]

    def migrate(self) -> None:
        Event = self.db.mock_model(model_name="Event", db_table="fm_event")
        self.db.add_column("fm_event", "status", models.CharField(max_length=1, default="U"))
        self.db.add_column("fm_event", "active_till", models.DateTimeField(blank=True, null=True))
        self.db.add_column(
            "fm_event",
            "close_timestamp",
            models.DateTimeField(blank=True, null=True),
        )
        self.db.add_column(
            "fm_event",
            "root",
            models.ForeignKey(Event, blank=True, null=True, on_delete=models.CASCADE),
        )
