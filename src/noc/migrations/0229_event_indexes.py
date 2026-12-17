# ----------------------------------------------------------------------
# event indexes
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["fm.0030_event_indexes"]

    def migrate(self) -> None:
        self.db.create_index("fm_event", ["status"])
        self.db.create_index("fm_event", ["timestamp"])
