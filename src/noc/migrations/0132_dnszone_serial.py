# ----------------------------------------------------------------------
# dnszone serial
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the DNS zone serial to an integer.

    Convert the dns_dnszone serial column from a string to an integer with a
    default value of 0.
    """

    aliases = ["dns.0025_dnszone_serial"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE dns_dnszone ALTER serial DROP DEFAULT")
        self.db.execute("ALTER TABLE dns_dnszone ALTER serial TYPE INTEGER USING serial::integer")
        self.db.execute("ALTER TABLE dns_dnszone ALTER serial SET DEFAULT 0")
        self.db.execute("ALTER TABLE dns_dnszone ALTER serial SET NOT NULL")
