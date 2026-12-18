# ----------------------------------------------------------------------
# notification link
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the link column to notifications.

    Add the link column to the main_notification table.
    """

    aliases = ["main.0015_notification_link"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_notification",
            "link",
            models.CharField(max_length=256, null=True, blank=True),
        )
