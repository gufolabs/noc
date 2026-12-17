# ----------------------------------------------------------------------
# no rcmd
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["peer.0019_no_rcmd"]

    def migrate(self) -> None:
        self.db.delete_column("peer_peeringpoint", "lg_rcmd")
        self.db.delete_column("peer_peeringpoint", "provision_rcmd")
