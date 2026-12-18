# ----------------------------------------------------------------------
# set activator shard
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign the default shard to activators.

    Assign the default shard to all existing activators.
    """

    aliases = ["sa.0039_set_activator_shard"]
    NAME = "default"

    def migrate(self) -> None:
        shard_id = self.db.execute("SELECT id FROM main_shard WHERE name=%s", [self.NAME])[0][0]
        self.db.execute("UPDATE sa_activator SET shard_id=%s", [shard_id])
