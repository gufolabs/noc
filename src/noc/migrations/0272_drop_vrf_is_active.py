# ---------------------------------------------------------------------
# Drop VRF.is_active
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["ip.0019_drop_vrf_is_active"]

    def migrate(self) -> None:
        self.db.delete_column("ip_vrf", "is_active")
