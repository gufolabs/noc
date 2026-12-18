# ----------------------------------------------------------------------
# dnszonerecord migrate prio
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Move record priority into the dedicated field.

    Move the leading priority number out of MX and SRV record values into the
    dedicated priority field.
    """

    aliases = ["dns.0027_dnszonerecord_migrate_prio"]

    def migrate(self) -> None:
        for id, content in self.db.execute(
            """
                SELECT r.id, r.right
                FROM dns_dnszonerecord r
                JOIN dns_dnszonerecordtype t ON (r.type_id = t.id)
                WHERE t.type IN ('MX', 'SRV') """
        ):
            if " " not in content:
                continue
            prio, rest = content.split(" ", 1)
            try:
                prio = int(prio)
            except ValueError:
                continue
            self.db.execute(
                """
                UPDATE dns_dnszonerecord
                SET
                    priority = %s,
                    "right" = %s
                WHERE id = %s
            """,
                [prio, rest, id],
            )
