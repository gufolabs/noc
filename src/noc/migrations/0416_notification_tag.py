# ---------------------------------------------------------------------
# main_notification.tag field
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the tag field to notifications.

    Add a tag field to notifications.
    """

    aliases = ["main.0050_notification_tag"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_notification",
            "tag",
            models.CharField(max_length=256, db_index=True, null=True, blank=True),
        )
