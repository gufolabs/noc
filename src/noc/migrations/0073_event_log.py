# ----------------------------------------------------------------------
# event log
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration

EVENT_STATUS_CHOICES = [("U", "Unclassified"), ("A", "Active"), ("C", "Closed")]


class Migration(BaseMigration):
    """Create the fm_eventlog table.

    Create the fm_eventlog table tracking event status changes.
    """

    aliases = ["fm.0017_event_log"]

    def migrate(self) -> None:
        # Mock Models
        Event = self.db.mock_model(model_name="Event", db_table="fm_event")

        # Model 'EventLog'
        self.db.create_table(
            "fm_eventlog",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("event", models.ForeignKey(Event, on_delete=models.CASCADE)),
                ("timestamp", models.DateTimeField()),
                (
                    "from_status",
                    models.CharField(max_length=1, choices=EVENT_STATUS_CHOICES),
                ),
                (
                    "to_status",
                    models.CharField(max_length=1, choices=EVENT_STATUS_CHOICES),
                ),
                ("message", models.TextField()),
            ),
        )
