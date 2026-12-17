# ----------------------------------------------------------------------
# no refresh config
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the Refresh Config trigger.

    Remove the Refresh Config event trigger and its use of the refresh_config
    PyRule.
    """

    aliases = ["fm.0040_no_refresh_config"]

    def migrate(self) -> None:
        self.db.execute(
            """
        DELETE FROM fm_eventtrigger
        WHERE pyrule_id IN (
            SELECT id FROM main_pyrule WHERE name = 'refresh_config'
        )
        """
        )
