# ----------------------------------------------------------------------
# no lg
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["peer.0018_no_lg"]

    def migrate(self) -> None:
        self.db.delete_table("peer_lgquerycommand")
        self.db.delete_table("peer_lgquerytype")
