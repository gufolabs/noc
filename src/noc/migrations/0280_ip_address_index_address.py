# ----------------------------------------------------------------------
# ip_address index address
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add an index on ip_address addresses.

    Add an index on the address column of the ip_address table.
    """

    aliases = ["ip.0027_ip_address_index_address"]

    def migrate(self) -> None:
        self.db.create_index("ip_address", ["address"])
