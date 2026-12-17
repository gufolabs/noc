# ----------------------------------------------------------------------
# selector shard prefix
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add prefix and shard filters to selectors.

    Add prefix table and shard filter references to managed object selectors.
    """

    aliases = ["sa.0041_selector_shard_prefix"]

    def migrate(self) -> None:
        Shard = self.db.mock_model(model_name="Shard", db_table="main_shard")
        PrefixTable = self.db.mock_model(model_name="PrefixTable", db_table="main_prefixtable")
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_prefix",
            models.ForeignKey(
                PrefixTable,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_shard",
            models.ForeignKey(
                Shard,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
