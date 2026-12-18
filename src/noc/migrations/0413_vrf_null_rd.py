# ----------------------------------------------------------------------
# Set VRF.rd to nullable/non-unique
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the VRF route distinguisher nullable.

    Make the route distinguisher of VRFs nullable and non-unique.
    """

    aliases = ["ip.0046_vrf_null_rd"]

    def migrate(self) -> None:
        self.db.execute('ALTER TABLE ip_vrf DROP CONSTRAINT "ip_vrf_rd_key"')
        self.db.execute("ALTER TABLE ip_vrf ALTER COLUMN rd DROP NOT NULL")
