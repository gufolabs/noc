# ----------------------------------------------------------------------
# fix ts indexes
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["pm.0003_fix_ts_indexes"]

    def migrate(self) -> None:
        pass
