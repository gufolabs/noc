# ----------------------------------------------------------------------
# drop eventclassificationrule drop_event
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the drop_event column.

    Remove the obsolete drop_event column from the fm_eventclassificationrule
    table.
    """

    aliases = ["fm.0020_drop_eventclassificationrule_drop_event"]

    def migrate(self) -> None:
        self.db.delete_column("fm_eventclassificationrule", "drop_event")
