# ----------------------------------------------------------------------
# no last modified
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["ip.0009_no_last_modified"]

    def migrate(self) -> None:
        self.db.delete_column("ip_ipv4block", "modified_by_id")
        self.db.delete_column("ip_ipv4block", "last_modified")
        self.db.delete_column("ip_ipv4address", "modified_by_id")
        self.db.delete_column("ip_ipv4address", "last_modified")
