# ----------------------------------------------------------------------
# eventtrigger handler
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the handler field to event triggers.

    Add the handler field to the fm_eventtrigger table.
    """

    aliases = ["fm.0043_eventtrigger_handler"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_eventtrigger",
            "handler",
            models.CharField(max_length=128, null=True, blank=True),
        )
