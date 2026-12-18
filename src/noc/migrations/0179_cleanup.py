# ----------------------------------------------------------------------
# cleanup
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the cleanup task schedule.

    Rename the main.cleanup_sessions task schedule to main.cleanup.
    """

    aliases = ["main.0023_cleanup"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_taskschedule SET periodic_name='main.cleanup' WHERE periodic_name='main.cleanup_sessions'"
        )
