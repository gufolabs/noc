# ----------------------------------------------------------------------
# ipv6 cleanup
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy IPv4-only tables.

    Drop the legacy IPv4-only tables, columns and the free_ip function after
    the unified schema migration.
    """

    aliases = ["ip.0015_ipv6_cleanup"]

    def migrate(self) -> None:
        # VRFGroup
        self.db.delete_column("ip_vrfgroup", "unique_addresses")
        # Delete obsolete tables
        self.db.delete_table("ip_ipv4block")
        self.db.delete_table("ip_ipv4address")
        self.db.delete_table("ip_ipv4blockaccess")
        self.db.delete_table("ip_ipv4blockbookmark")
        self.db.delete_table("ip_ipv4addressrange")
        self.db.execute("DROP FUNCTION free_ip(INTEGER,CIDR)")
