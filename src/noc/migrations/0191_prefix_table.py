# ----------------------------------------------------------------------
# prefix table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import CIDRField


class Migration(BaseMigration):
    """Create the PrefixTable and PrefixTablePrefix tables.

    Create the PrefixTable and PrefixTablePrefix tables for custom prefix
    lists.
    """

    aliases = ["main.0035_prefix_table"]

    def migrate(self) -> None:
        self.db.create_table(
            "main_prefixtable",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=128, unique=True)),
                ("description", models.TextField(null=True, blank=True)),
            ),
        )

        PrefixTable = self.db.mock_model(model_name="PrefixTable", db_table="main_prefixtable")

        self.db.create_table(
            "main_prefixtableprefix",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "table",
                    models.ForeignKey(PrefixTable, on_delete=models.CASCADE),
                ),
                (
                    "afi",
                    models.CharField(max_length=1, choices=[("4", "IPv4"), ("6", "IPv6")]),
                ),
                ("prefix", CIDRField()),
            ),
        )
