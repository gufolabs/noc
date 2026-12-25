# ----------------------------------------------------------------------
# Add message_type to Template models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import uuid
from collections import defaultdict

# Third-party modules
import orjson
from django.contrib.postgres.fields import ArrayField
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Create the notification group subscription tables.

    Create the notification group user subscription table and add the uuid,
    message policy, message types, members, subscription and condition fields
    to notification groups.
    """

    aliases = ["main.0076_notification_group_add_subscription"]

    def create_subscription(self) -> None:
        # Mock Models
        NotificationGroup = self.db.mock_model(
            model_name="NotificationGroup", db_table="main_notificationgroup"
        )
        TimePattern = self.db.mock_model(model_name="TimePattern", db_table="main_timepattern")
        User = self.db.mock_model(model_name="User", db_table="auth_user")

        # Model 'NotificationGroupUser'
        self.db.create_table(
            "main_notificationgroupusersubscription",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "notification_group",
                    models.ForeignKey(
                        NotificationGroup,
                        on_delete=models.CASCADE,
                    ),
                ),
                (
                    "time_pattern",
                    models.ForeignKey(
                        TimePattern,
                        on_delete=models.CASCADE,
                        null=True,
                        blank=True,
                    ),
                ),
                ("user", models.ForeignKey(User, on_delete=models.CASCADE)),
                (
                    "expired_at",
                    models.DateTimeField(null=True, blank=True),
                ),
                ("suppress", models.BooleanField(default=False)),
                (
                    "watch",
                    models.CharField(max_length=100, null=True, blank=True),
                ),
                ("remote_system", DocumentReferenceField("self", null=True, blank=True)),
            ),
        )
        self.db.create_index(
            "main_notificationgroupusersubscription",
            [
                "notification_group_id",
                "user_id",
                "watch",
            ],
            unique=True,
        )

    def migrate(self) -> None:
        self.create_subscription()
        self.db.add_column("main_notificationgroup", "uuid", models.UUIDField(null=True))
        for (id,) in self.db.execute("SELECT id FROM main_notificationgroup"):
            u = str(uuid.uuid4())
            self.db.execute(
                "UPDATE main_notificationgroup SET uuid=%s WHERE id =%s and uuid IS NULL", [u, id]
            )
        self.db.add_column(
            "main_notificationgroup",
            "message_register_policy",
            models.CharField(max_length=1, default="d"),
        )
        self.db.add_column(
            "main_notificationgroup",
            "message_types",
            models.JSONField(null=True, blank=True, default=lambda: "[]"),
        )
        self.db.add_column(
            "main_notificationgroup",
            "static_members",
            models.JSONField(null=True, blank=True, default=lambda: "[]"),
        )
        self.db.add_column(
            "main_notificationgroup",
            "subscription_settings",
            models.JSONField(null=True, blank=True, default=lambda: "[]"),
        )
        self.db.add_column(
            "main_notificationgroup",
            "subscription_to",
            ArrayField(
                models.CharField(max_length=100), null=True, blank=True, default=lambda: "{}"
            ),
        )
        self.db.add_column(
            "main_notificationgroup",
            "conditions",
            models.JSONField(
                null=True,
                blank=True,
                default=lambda: "[]",
            ),
        )
        r = defaultdict(list)
        for ng, tp, method, contact in self.db.execute(
            "SELECT notification_group_id, time_pattern_id, notification_method, params FROM main_notificationgroupother"
        ):
            r[ng].append(
                {
                    "contact": contact,
                    "notification_method": method,
                    "time_patter": tp or None,
                }
            )
        for ng, members in r.items():
            self.db.execute(
                """UPDATE main_notificationgroup SET static_members = %s::jsonb WHERE id = %s""",
                [orjson.dumps(members).decode(), ng],
            )
        for ng, tp, user in self.db.execute(
            "SELECT notification_group_id, time_pattern_id, user_id FROM main_notificationgroupuser"
        ):
            self.db.execute(
                "INSERT INTO main_notificationgroupusersubscription(notification_group_id, user_id) VALUES(%s,%s)",
                [ng, user],
            )
        self.db.delete_table("main_notificationgroupuser")
        self.db.delete_table("main_notificationgroupother")
