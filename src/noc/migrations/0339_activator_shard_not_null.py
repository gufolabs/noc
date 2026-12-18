# ----------------------------------------------------------------------
# activator shard not null
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the activator shard mandatory.

    Make the shard reference mandatory on activators.
    """

    aliases = ["sa.0040_activator_shard_not_null"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_activator ALTER shard_id SET NOT NULL")
