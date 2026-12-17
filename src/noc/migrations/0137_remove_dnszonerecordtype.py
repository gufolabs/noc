# ----------------------------------------------------------------------
# remove dnszonerecordtype
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the dns_dnszonerecordtype table.

    Remove the record type reference column and drop the dns_dnszonerecordtype
    table.
    """

    aliases = ["dns.0030_remove_dnszonerecordtype"]

    def migrate(self) -> None:
        self.db.delete_column("dns_dnszonerecord", "type_id")
        self.db.delete_table("dns_dnszonerecordtype")
