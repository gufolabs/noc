# ----------------------------------------------------------------------
# event indexes
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add indexes to the fm_event table.

    Add indexes on the status and timestamp columns of the fm_event table.
    """

    aliases = ["fm.0030_event_indexes"]

    def migrate(self) -> None:
        self.db.create_index("fm_event", ["status"])
        self.db.create_index("fm_event", ["timestamp"])
