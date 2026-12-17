# ----------------------------------------------------------------------
#  OrderMap
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the main_ordermap table.

    Create the main_ordermap table for customizing object display order.
    """

    aliases = ["main.0057_ordermap"]

    def migrate(self) -> None:
        # Model 'Color'
        self.db.create_table(
            "main_ordermap",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("model", models.CharField(max_length=64)),
                ("ref_id", models.CharField(max_length=24)),
                ("name", models.CharField(max_length=256)),
            ),
        )
        self.db.create_index("main_ordermap", ["model", "ref_id"], unique=True)
