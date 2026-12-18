# ---------------------------------------------------------------------
# Cleanup SubInterface's is_* indexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the obsolete subinterface indexes.

    Drop the obsolete is_* single-column indexes from the subinterfaces
    collection in MongoDB.
    """

    aliases = ["inv.0005_cleanup_sub_indexes"]

    def migrate(self) -> None:
        c = self.mongo_db["noc.subinterfaces"]
        for i in ("is_ipv4_1", "is_ipv6_1", "is_bridge_1"):
            with suppress(Exception):
                c.drop_index(i)
