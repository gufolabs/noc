# ----------------------------------------------------------------------
# priority color
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add colors to event priorities.

    Add the font_color and background_color columns to the fm_eventpriority
    table.
    """

    aliases = ["fm.0004_priority_color"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_eventpriority",
            "font_color",
            models.CharField(max_length=32, blank=True, null=True),
        )
        self.db.add_column(
            "fm_eventpriority",
            "background_color",
            models.CharField(max_length=32, blank=True, null=True),
        )
