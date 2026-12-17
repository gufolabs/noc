# ----------------------------------------------------------------------
# Create affected_maintenances index.
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0244_managedobject_affected_index"]

    def migrate(self) -> None:
        self.db.execute(
            """
            CREATE INDEX sa_managedobject_affected_maintenances_idx
            ON "sa_managedobject" USING GIN("affected_maintenances")
        """
        )
