# ----------------------------------------------------------------------
# dnsserver drop old provisioning
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop legacy DNS server provisioning columns.

    Drop the legacy generator and provisioning columns from the DNS server
    table.
    """

    aliases = ["dns.0035_dnsserver_drop_old_provisioning"]

    def migrate(self) -> None:
        for c in ["generator_name", "location", "provisioning", "autozones_path"]:
            self.db.delete_column("dns_dnsserver", c)
