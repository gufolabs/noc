# ----------------------------------------------------------------------
# drop config
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy cm_config table.

    The table is no longer used after the migration to managed objects.
    """

    aliases = ["cm.0017_drop_config"]

    def migrate(self) -> None:
        self.db.delete_table("cm_config")
