# ----------------------------------------------------------------------
# enlarge event data key
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Enlarge the event data key column.

    Enlarge the key column of the fm_eventdata table to 256 characters.
    """

    aliases = ["fm.0008_enlarge_event_data_key"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE fm_eventdata ALTER key TYPE VARCHAR(256)")
