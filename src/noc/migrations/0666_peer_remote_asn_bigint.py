# ----------------------------------------------------------------------
# Change Migrate Peer.remote_asn type to bigint
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC module
# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["peer.0048_peer_remote_asn_bigint"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE peer_peer ALTER remote_asn TYPE BIGINT")
        self.db.execute("ALTER TABLE peer_peer ALTER remote_asn DROP NOT NULL")
