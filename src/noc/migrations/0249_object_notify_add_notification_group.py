# ----------------------------------------------------------------------
# object notify and notification group
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add notification groups to object notification rules.

    Add a notification group reference to object notification rules.
    """

    aliases = ["cm.0012_object_notify_add_notification_group"]

    def migrate(self) -> None:
        NotificationGroup = self.db.mock_model(
            model_name="NotificationGroup", db_table="main_notificationgroup"
        )
        self.db.add_column(
            "cm_objectnotify",
            "notification_group",
            models.ForeignKey(
                NotificationGroup,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
