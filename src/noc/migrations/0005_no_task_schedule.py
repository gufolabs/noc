# ----------------------------------------------------------------------
# no task schedule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["main.0002_no_task_schedule"]

    def migrate(self) -> None:
        pass

    def backwards(self) -> None:
        pass
