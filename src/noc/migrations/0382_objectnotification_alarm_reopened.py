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
    """Add the alarm_reopened event to notifications.

    Add the alarm_reopened event flag to object notifications.
    """

    aliases = ["sa.0083_objectnotification_alarm_reopened"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_objectnotification",
            "alarm_reopened",
            models.BooleanField(default=False),
        )
