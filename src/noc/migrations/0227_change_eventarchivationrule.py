# ----------------------------------------------------------------------
# change eventarchivationrule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["fm.0028_change_eventarchivationrule"]

    def migrate(self) -> None:
        self.db.create_index("fm_eventarchivationrule", ["event_class_id", "action"], unique=True)
        with suppress(Exception):
            self.db.create_index("fm_eventarchivationrule", ["event_class_id"], unique=True)
