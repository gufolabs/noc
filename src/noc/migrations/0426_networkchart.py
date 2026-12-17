# ----------------------------------------------------------------------
# networkchart
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the inv_networkchart table.

    Create the inv_networkchart table for network chart definitions.
    """

    aliases = ["inv.0004_networkchart"]

    def migrate(self) -> None:
        ManagedObjectSelector = self.db.mock_model(
            model_name="ManagedObjectSelector", db_table="sa_managedobjectselector"
        )
        self.db.create_table(
            "inv_networkchart",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                ("description", models.TextField(blank=True, null=True)),
                ("is_active", models.BooleanField(default=True)),
                ("selector", models.ForeignKey(ManagedObjectSelector, on_delete=models.CASCADE)),
            ),
        )
