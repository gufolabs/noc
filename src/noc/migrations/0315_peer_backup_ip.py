# ----------------------------------------------------------------------
# peer backup ip
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import INETField


class Migration(BaseMigration):
    """Add backup IP fields to peers.

    Add local and remote backup IP fields to peers.
    """

    aliases = ["peer.0030_peer_backup_ip"]

    def migrate(self) -> None:
        # Adding field 'Peer.remote_backup_ip'
        self.db.add_column("peer_peer", "remote_backup_ip", INETField(null=True, blank=True))
        # Adding field 'Peer.local_backup_ip'
        self.db.add_column("peer_peer", "local_backup_ip", INETField(null=True, blank=True))
