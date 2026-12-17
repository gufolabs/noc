# ----------------------------------------------------------------------
# rename DES3xxx
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0013_rename_DES3xxx"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='DLink.DES3xxx' WHERE profile_name='DLink.DES35xx'"
        )
