# ----------------------------------------------------------------------
# extend description
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert peering descriptions to text.

    Convert the description columns of the AS, community and peer tables to
    text.
    """

    aliases = ["peer.0044_extend_description"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE peer_as ALTER description TYPE TEXT")
        self.db.execute("ALTER TABLE peer_community ALTER description TYPE TEXT")
        self.db.execute("ALTER TABLE peer_peer ALTER description TYPE TEXT")
