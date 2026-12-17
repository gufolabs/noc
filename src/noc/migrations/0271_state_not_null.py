# ---------------------------------------------------------------------
# Set .state NOT NULL
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the resource state reference mandatory.

    Make the resource state reference mandatory on VRFs, prefixes and
    addresses.
    """

    aliases = ["ip.0018_state_not_null"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE ip_vrf ALTER state_id SET NOT NULL")
        self.db.execute("ALTER TABLE ip_prefix ALTER state_id SET NOT NULL")
        self.db.execute("ALTER TABLE ip_address ALTER state_id SET NOT NULL")
