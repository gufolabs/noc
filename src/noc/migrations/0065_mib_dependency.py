# ----------------------------------------------------------------------
# mib dependency
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the fm_mibdependency table.

    Create the fm_mibdependency table tracking MIB to MIB dependencies.
    """

    aliases = ["fm.0009_mib_dependency"]

    def migrate(self) -> None:
        # Mock Models
        MIB = self.db.mock_model(model_name="MIB", db_table="fm_mib")

        # Model 'MIBDependency'
        self.db.create_table(
            "fm_mibdependency",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("mib", models.ForeignKey(MIB, on_delete=models.CASCADE)),
                (
                    "requires_mib",
                    models.ForeignKey(
                        MIB,
                        related_name="requiredbymib_set",
                        on_delete=models.CASCADE,
                    ),
                ),
            ),
        )
        self.db.create_index("fm_mibdependency", ["mib_id", "requires_mib_id"], unique=True)
