# ----------------------------------------------------------------------
# no sae profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0028_noc_sae_profile"]

    def migrate(self) -> None:
        self.db.execute(
            "UPDATE sa_managedobject SET name=%s,profile_name=%s WHERE name=%s",
            ["SAE", "NOC.SAE", "ROOT"],
        )
