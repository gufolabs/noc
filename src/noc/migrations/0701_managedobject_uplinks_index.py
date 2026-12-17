# ----------------------------------------------------------------------
# Create managedobject_uplinks index.
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the uplinks index.

    Create a GIN index on the uplinks field of the managed object table and
    reset diagnostics with the legacy config section.
    """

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
