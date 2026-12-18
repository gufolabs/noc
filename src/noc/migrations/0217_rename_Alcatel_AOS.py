# ----------------------------------------------------------------------
# rename Alcatel AOS
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the Alcatel.AOS profile.

    Rename the Alcatel.AOS managed object profile to Alcatel.OS62xx.
    """

    aliases = ["sa.0018_rename_Alcatel_AOS"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='Alcatel.OS62xx' WHERE profile_name='Alcatel.AOS'"
        )
