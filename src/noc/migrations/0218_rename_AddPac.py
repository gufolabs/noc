# ----------------------------------------------------------------------
# rename AddPac
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the VoiceFinder.AddPack profile.

    Rename the VoiceFinder.AddPack managed object profile to AddPac.APOS.
    """

    aliases = ["sa.0019_rename_AddPac"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='AddPac.APOS' WHERE profile_name='VoiceFinder.AddPack'"
        )
