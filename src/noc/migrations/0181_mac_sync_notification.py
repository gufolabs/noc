# ----------------------------------------------------------------------
# mac sync notification
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Register the ip.sync_macs notification.

    Register the ip.sync_macs system notification if it is not defined yet.
    """

    aliases = ["main.0025_mac_sync_notification"]

    def migrate(self) -> None:
        if (
            self.db.execute(
                "SELECT COUNT(*) FROM main_systemnotification WHERE name=%s", ["ip.sync_macs"]
            )[0][0]
            == 0
        ):
            self.db.execute(
                "INSERT INTO main_systemnotification(name) VALUES(%s)", ["ip.sync_macs"]
            )
