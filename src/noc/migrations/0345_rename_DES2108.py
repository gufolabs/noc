# ----------------------------------------------------------------------
# rename DES2108
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the DLink.DES2108 profile.

    Rename the DLink.DES2108 managed object profile to DLink.DES21xx.
    """

    aliases = ["sa.0046_rename_DES2108"]

    def migrate(self) -> None:
        self.db.execute(
            """
        UPDATE sa_managedobject
        SET profile_name='DLink.DES21xx'
        WHERE profile_name='DLink.DES2108'"""
        )
