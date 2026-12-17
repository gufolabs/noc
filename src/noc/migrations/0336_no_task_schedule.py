# ----------------------------------------------------------------------
# no task schedule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy sa_taskschedule table.

    Drop the legacy sa_taskschedule table.
    """

    aliases = ["sa.0037_no_task_schedule"]

    def migrate(self) -> None:
        self.db.delete_table("sa_taskschedule")
