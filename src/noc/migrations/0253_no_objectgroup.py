# ----------------------------------------------------------------------
# drop groups and fields
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove object groups from notification rules.

    Remove the object group reference from object notification rules.
    """

    aliases = ["cm.0016_no_objectgroup"]

    def migrate(self) -> None:
        # Drop groups and fields
        self.db.delete_column("cm_objectnotify", "group_id")
