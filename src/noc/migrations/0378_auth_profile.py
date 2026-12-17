# ----------------------------------------------------------------------
# auth profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the AuthProfile table.

    Create the AuthProfile table for storing credentials and add an auth
    profile reference to managed objects.
    """

    aliases = ["sa.0079_auth_profile"]

    def migrate(self) -> None:
        self.db.create_table(
            "sa_authprofile",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                ("description", models.TextField(null=True, blank=True)),
                ("type", models.CharField(max_length=1)),
                ("user", models.CharField(max_length=32, blank=True, null=True)),
                ("password", models.CharField(max_length=32, blank=True, null=True)),
                (
                    "super_password",
                    models.CharField(max_length=32, blank=True, null=True),
                ),
                ("snmp_ro", models.CharField(blank=True, null=True, max_length=64)),
                ("snmp_rw", models.CharField(blank=True, null=True, max_length=64)),
            ),
        )
        # Mock Models
        AuthProfile = self.db.mock_model(model_name="AuthProfile", db_table="sa_authprofile")

        self.db.add_column(
            "sa_managedobject",
            "auth_profile",
            models.ForeignKey(
                AuthProfile,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
