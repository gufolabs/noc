# ----------------------------------------------------------------------
# merge Dlink
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Merge the DLink.D_S3xxx profiles.

    Merge the DLink.D_S3xxx managed object profiles into DLink.DxS.
    """

    aliases = ["sa.0032_merge_DLink"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET profile_name='DLink.DxS' WHERE profile_name LIKE 'DLink.D_S3xxx'"
        )
