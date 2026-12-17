# ---------------------------------------------------------------------
# no object group
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy object group tables.

    Drop the legacy managed object group tables and selector group filters.
    """

    aliases = ["sa.0026_no_objectgroup"]

    def migrate(self) -> None:
        self.db.delete_table("sa_managedobject_groups")
        self.db.delete_table("sa_managedobjectselector_filter_groups")
        self.db.delete_table("sa_objectgroup")
