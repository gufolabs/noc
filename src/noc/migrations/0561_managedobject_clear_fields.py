# ----------------------------------------------------------------------
# Remove unused legacy fields from ManagedObject model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy collector_id column.

    Applied to the managed object table if the column is present.
    """

    aliases = ["sa.0199_managedobject_clear_fields"]

    def migrate(self) -> None:
        if self.db.has_column("sa_managedobject", "collector_id"):
            self.db.delete_column("sa_managedobject", "collector_id")
