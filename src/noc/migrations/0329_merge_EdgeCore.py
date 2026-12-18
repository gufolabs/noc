# ----------------------------------------------------------------------
# merge EdgeCore
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Merge the EdgeCore.ES* profiles.

    Merge the EdgeCore.ES* managed object profiles into EdgeCore.ES.
    """

    aliases = ["sa.0030_merge_EdgeCore"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='EdgeCore.ES' WHERE profile_name LIKE 'EdgeCore.ES%%'"
        )
