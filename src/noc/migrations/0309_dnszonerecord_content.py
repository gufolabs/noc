# ----------------------------------------------------------------------
# Enlarge DNSZoneRecord.content
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Enlarge the DNS record content column.

    Enlarge the content column of the DNS zone record table to 65536
    characters.
    """

    aliases = ["dns.0041_dnszonerecord_content"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE dns_dnszonerecord ALTER content TYPE VARCHAR(65536)")
