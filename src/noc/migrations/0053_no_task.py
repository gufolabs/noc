# ----------------------------------------------------------------------
# no task
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy sa_task table.

    Drop the legacy sa_task table in favor of the task schedule.
    """

    aliases = ["sa.0004_no_task"]

    def migrate(self) -> None:
        self.db.delete_table("sa_task")
