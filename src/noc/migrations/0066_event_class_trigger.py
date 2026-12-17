# ----------------------------------------------------------------------
# event class trigger
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the trigger column to event classes.

    Add the trigger column to the fm_eventclass table.
    """

    aliases = ["fm.0010_event_class_trigger"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_eventclass",
            "trigger",
            models.CharField(max_length=64, null=True, blank=True),
        )
