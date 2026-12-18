# ----------------------------------------------------------------------
# extend dnszone name
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Enlarge the DNS zone name column.

    Enlarge the name column of the dns_dnszone table to 256 characters.
    """

    aliases = ["dns.0021_extend_dnszone_name"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE dns_dnszone ALTER name TYPE VARCHAR(256)")
