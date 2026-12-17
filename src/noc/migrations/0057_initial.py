# ----------------------------------------------------------------------
# initial
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the fm_mib and fm_mibdata tables.

    Create the fm_mib and fm_mibdata tables for storing MIB definitions and
    their OIDs.
    """

    aliases = ["fm.0001_initial"]

    def migrate(self) -> None:
        # Model 'MIB'
        self.db.create_table(
            "fm_mib",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                ("description", models.TextField(blank=True, null=True)),
                ("last_updated", models.DateTimeField()),
                ("uploaded", models.DateTimeField()),
            ),
        )

        # Mock Models
        MIB = self.db.mock_model(model_name="MIB", db_table="fm_mib")

        # Model 'MIBData'
        self.db.create_table(
            "fm_mibdata",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("mib", models.ForeignKey(MIB, on_delete=models.CASCADE)),
                ("oid", models.CharField(max_length=128, unique=True)),
                ("name", models.CharField(max_length=128, unique=True)),
                ("description", models.TextField(blank=True, null=True)),
            ),
        )
