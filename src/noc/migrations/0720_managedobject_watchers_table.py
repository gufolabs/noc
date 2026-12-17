# ----------------------------------------------------------------------
# Create ManagedObject watchers table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class ObjectEffect(models.TextChoices):
    SUBSCRIPTION = "subscription", "Subscription"
    MAINTENANCE = "maintenance", "Maintenance"
    WF_EVENT = "wf_event", "WF Event"
    WIPING = "wiping", "Wiping"
    SUSPEND_JOB = "suspend_job", "Suspend Job"
    DIAGNOSTIC_CHECK = "diagnostic_check", "Diagnostic Check"


class Migration(BaseMigration):
    """Create the managed object watchers table.

    Create the managed object watchers table with the effect, key and
    scheduling fields, and add the watcher wait timestamp to managed objects.
    """

    aliases = ["sa.0267_managedobject_watchers_table"]

    def migrate(self) -> None:
        ManagedObject = self.db.mock_model(model_name="ManagedObject", db_table="sa_managedobject")
        self.db.create_table(
            "sa_managedobjectwatchers",
            (
                ("id", models.AutoField(primary_key=False, auto_created=True)),
                (
                    "managed_object",
                    models.ForeignKey(ManagedObject, on_delete=models.CASCADE),
                ),
                (
                    "effect",
                    models.CharField(
                        choices=ObjectEffect.choices,
                        max_length=20,
                        blank=False,
                        null=False,
                    ),
                ),
                (
                    "key",
                    models.CharField(max_length=64, null=False, blank=True, default=""),
                ),
                ("once", models.BooleanField(default=True)),
                ("wait_avail", models.BooleanField(default=False)),
                (
                    "after",
                    models.DateTimeField(auto_now_add=False, null=True, blank=True),
                ),
                (
                    "args",
                    models.JSONField(null=True, blank=True, default=lambda: "{}"),
                ),
                # Before Postgres 15 nulls not equals. It and unique constraints not worked for NULL value
                (
                    "remote_system",
                    models.CharField(max_length=24, null=False, blank=True, default=""),
                ),
            ),
        )
        self.db.execute(
            """ALTER TABLE sa_managedobjectwatchers
             ADD CONSTRAINT sa_managedobjectwatchers_uniques
             UNIQUE (managed_object_id,effect,key,remote_system)
             """
        )
        self.db.add_column(
            "sa_managedobject",
            "watcher_wait_ts",
            models.DateTimeField(blank=True, null=True),
        )
        self.db.create_index("sa_managedobject", ["watcher_wait_ts"], unique=False)
