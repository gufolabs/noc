# ----------------------------------------------------------------------
# map task reduce null
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0066_map_task_reduce_null"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_maptask ALTER task_id DROP NOT NULL")
