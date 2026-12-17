# ----------------------------------------------------------------------
# drop update_event_classification
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the update_event_classification function.

    Drop the obsolete update_event_classification PostgreSQL function.
    """

    aliases = ["fm.0022_drop_update_event_classification"]

    def migrate(self) -> None:
        self.db.execute(
            "DROP FUNCTION update_event_classification(INTEGER,INTEGER,INTEGER,INTEGER,INTEGER,TEXT,TEXT,TEXT[][])"
        )
