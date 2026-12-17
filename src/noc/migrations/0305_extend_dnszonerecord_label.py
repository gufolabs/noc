# ----------------------------------------------------------------------
# extend dnszonerecord label
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Enlarge the DNS record name column.

    Extend the name column of the DNS zone record table to 64 characters.
    """

    aliases = ["dns.0037_extend_dnszonerecord_label"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE dns_dnszonerecord ALTER name TYPE VARCHAR(64)")
