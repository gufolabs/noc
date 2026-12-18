# ----------------------------------------------------------------------
# rename ALS
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the ALS.7200 profiles.

    Rename the ALS.7200 managed object profiles to Alsitec.7200.
    """

    aliases = ["sa.0129_rename_ALS"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='Alsitec.7200' WHERE profile_name LIKE 'ALS.7200'"
        )
