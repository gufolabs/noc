# ----------------------------------------------------------------------
# drop activator
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the activator, collector and shard tables.

    Drop the activator, collector and shard tables after the microservice pool
    migration.
    """

    aliases = ["sa.0106_drop_activator"]

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobjectselector", "filter_activator_id")
        self.db.delete_table("sa_activator")
        self.db.delete_table("sa_collector")
        self.db.delete_table("main_shard")
