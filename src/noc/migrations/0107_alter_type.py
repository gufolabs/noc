# ----------------------------------------------------------------------
# alter type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the type column from the VC table.

    Remove the type column from the VC table and make the VC domain type
    mandatory.
    """

    aliases = ["vc.0005_alter_type"]

    def migrate(self) -> None:
        self.db.delete_column("vc_vc", "type_id")
        self.db.execute("ALTER TABLE vc_vcdomain ALTER COLUMN type_id SET NOT NULL")
