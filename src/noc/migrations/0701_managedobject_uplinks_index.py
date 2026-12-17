# ----------------------------------------------------------------------
# Create managedobject_uplinks index.
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0249_managedobject_uplinks_index"]

    def migrate(self) -> None:
        self.db.execute(
            """
            CREATE INDEX x_sa_managedobject_uplinks
            ON "sa_managedobject" USING GIN("uplinks")
        """
        )
        # Remove config field from diagnostics
        self.db.execute(
            """
            UPDATE sa_managedobject
            SET diagnostics = '{}'::jsonb
            WHERE diagnostics -> 'SA' ? 'config'
        """
        )
