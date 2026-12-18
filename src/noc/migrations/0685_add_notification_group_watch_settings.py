# ----------------------------------------------------------------------
# Add Notification Group Settings to User
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Split the user subscriptions into settings.

    Split notification group user subscriptions into a settings table and a
    separate subscription table for watched instances.
    """

    aliases = ["main.0078_add_notification_group_watch_settings"]

    def migrate(self) -> None:
        self.db.delete_column("main_notificationgroupusersubscription", "watch")
        self.db.delete_column("main_notificationgroupusersubscription", "remote_system")
        self.db.execute(
            "ALTER TABLE main_notificationgroupusersubscription RENAME TO main_notificationgroupusersettings"
        )
        # Model 'NotificationGroupUser'
        NotificationGroup = self.db.mock_model(
            model_name="NotificationGroup", db_table="main_notificationgroup"
        )
        self.db.create_table(
            "main_notificationgroupsubscription",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "notification_group",
                    models.ForeignKey(
                        NotificationGroup,
                        on_delete=models.CASCADE,
                    ),
                ),
                ("model_id", models.CharField(max_length=50)),
                ("instance_id", models.CharField(max_length=100)),
                (
                    "watchers",
                    ArrayField(
                        models.CharField(max_length=100),
                        null=True,
                        blank=True,
                        default=lambda: "{}",
                    ),
                ),
                (
                    "suppresses",
                    ArrayField(
                        models.CharField(max_length=100),
                        null=True,
                        blank=True,
                        default=lambda: "{}",
                    ),
                ),
                ("remote_system", DocumentReferenceField("self", null=True, blank=True)),
            ),
        )
        self.db.create_index(
            "main_notificationgroupsubscription",
            [
                "notification_group_id",
                "model_id",
                "instance_id",
                "remote_system",
            ],
            unique=True,
        )
