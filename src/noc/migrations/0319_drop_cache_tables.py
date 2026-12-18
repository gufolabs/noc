# ----------------------------------------------------------------------
# drop cache tables
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy peer cache tables.

    Drop the legacy prefix list and WHOIS cache tables of the peer application.
    """

    aliases = ["peer.0034_drop_cache_tables"]

    def migrate(self) -> None:
        self.db.delete_table("peer_prefixlistcache")
        self.db.delete_table("peer_whoiscache")
        self.db.delete_table("peer_whoislookup")
        self.db.delete_table("peer_whoisdatabase")
