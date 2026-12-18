# ----------------------------------------------------------------------
# dnszonerecord set type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Fill the type field of DNS zone records.

    Fill the plain type field of DNS zone records from their record type
    reference.
    """

    aliases = ["dns.0029_dnszonerecord_set_type"]

    def migrate(self) -> None:
        self.db.execute(
            """
        UPDATE dns_dnszonerecord r
        SET
            type = (
                SELECT type
                FROM dns_dnszonerecordtype
                WHERE
                    id = r.type_id
            )
        """
        )
