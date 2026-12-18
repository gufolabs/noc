# ----------------------------------------------------------------------
# rename Siemens
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the Siemens.HIX5630 profile.

    Rename the Siemens.HIX5630 managed object profile to NSN.hiX56xx.
    """

    aliases = ["sa.0080_rename_Siemens"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='NSN.hiX56xx' WHERE profile_name='Siemens.HIX5630'"
        )
