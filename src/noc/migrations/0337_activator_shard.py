# ----------------------------------------------------------------------
# activator shard
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the shard reference to activators.

    Add a shard reference to activators.
    """

    aliases = ["sa.0038_activator_shard"]

    def migrate(self) -> None:
        Shard = self.db.mock_model(model_name="Shard", db_table="main_shard")

        self.db.add_column(
            "sa_activator",
            "shard",
            models.ForeignKey(Shard, null=True, blank=True, on_delete=models.CASCADE),
        )
