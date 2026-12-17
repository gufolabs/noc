# ----------------------------------------------------------------------
# access and notify
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration

OBJECT_TYPES = ["config", "dns", "prefixlist", "rpsl"]
OBJECT_TYPE_CHOICES = [(x, x) for x in OBJECT_TYPES]


class Migration(BaseMigration):
    """Create per-object location, access and notification tables.

    Replace the object category notification fields with per-object location,
    access and notification tables: create ObjectLocation, ObjectAccess and
    ObjectNotify and add the location column to all configuration object
    tables.
    """

    aliases = ["cm.0009_access_and_notify"]

    def migrate(self) -> None:
        self.db.delete_column("cm_objectcategory", "notify_immediately")
        self.db.delete_column("cm_objectcategory", "notify_delayed")

        self.db.create_table(
            "cm_objectlocation",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                (
                    "description",
                    models.CharField(max_length=128, null=True, blank=True),
                ),
            ),
        )

        ObjectLocation = self.db.mock_model(
            model_name="ObjectLocation", db_table="cm_objectlocation"
        )

        self.db.execute(
            "INSERT INTO cm_objectlocation(name,description) values(%s,%s)",
            ["default", "default location"],
        )
        loc_id = self.db.execute("SELECT id FROM cm_objectlocation WHERE name=%s", ["default"])[0][
            0
        ]

        for ot in OBJECT_TYPES:
            self.db.add_column(
                f"cm_{ot}",
                "location",
                models.ForeignKey(ObjectLocation, null=True, blank=True, on_delete=models.CASCADE),
            )
            self.db.execute(f"UPDATE cm_{ot} SET location_id=%s", [loc_id])
            self.db.execute(f"ALTER TABLE cm_{ot} ALTER location_id SET NOT NULL")

        # Mock Models
        ObjectCategory = self.db.mock_model(
            model_name="ObjectCategory", db_table="cm_objectcategory"
        )
        ObjectLocation = self.db.mock_model(
            model_name="ObjectLocation", db_table="cm_objectlocation"
        )
        User = self.db.mock_model(model_name="User", db_table="auth_user")

        # Model 'ObjectAccess'
        self.db.create_table(
            "cm_objectaccess",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("type", models.CharField(max_length=16, choices=OBJECT_TYPE_CHOICES)),
                (
                    "category",
                    models.ForeignKey(
                        ObjectCategory,
                        blank=True,
                        null=True,
                        on_delete=models.CASCADE,
                    ),
                ),
                (
                    "location",
                    models.ForeignKey(
                        ObjectLocation,
                        blank=True,
                        null=True,
                        on_delete=models.CASCADE,
                    ),
                ),
                ("user", models.ForeignKey(User, on_delete=models.CASCADE)),
            ),
        )

        # Mock Models
        ObjectCategory = self.db.mock_model(
            model_name="ObjectCategory", db_table="cm_objectcategory"
        )
        ObjectLocation = self.db.mock_model(
            model_name="ObjectLocation", db_table="cm_objectlocation"
        )

        # Model 'ObjectNotify'
        self.db.create_table(
            "cm_objectnotify",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("type", models.CharField(max_length=16, choices=OBJECT_TYPE_CHOICES)),
                (
                    "category",
                    models.ForeignKey(
                        ObjectCategory,
                        blank=True,
                        null=True,
                        on_delete=models.CASCADE,
                    ),
                ),
                (
                    "location",
                    models.ForeignKey(
                        ObjectLocation,
                        blank=True,
                        null=True,
                        on_delete=models.CASCADE,
                    ),
                ),
                ("emails", models.CharField(max_length=128)),
                ("notify_immediately", models.BooleanField()),
                ("notify_delayed", models.BooleanField()),
            ),
        )
