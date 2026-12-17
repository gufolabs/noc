# ----------------------------------------------------------------------
# no rcmd
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove provisioning columns from peering points.

    Remove the lg_rcmd and provision_rcmd columns from the peer_peeringpoint
    table.
    """

    aliases = ["peer.0019_no_rcmd"]

    def migrate(self) -> None:
        self.db.delete_column("peer_peeringpoint", "lg_rcmd")
        self.db.delete_column("peer_peeringpoint", "provision_rcmd")
