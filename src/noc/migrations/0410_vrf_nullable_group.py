# ----------------------------------------------------------------------
# Make VRF.vrf_group nullable
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the VRF group reference nullable.

    Make the VRF group reference of VRFs nullable.
    """

    aliases = ["ip.0043_vrf_nullable_group"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE ip_vrf ALTER vrf_group_id DROP NOT NULL")
