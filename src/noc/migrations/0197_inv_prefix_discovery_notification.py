# ----------------------------------------------------------------------
# inv prefix_discovery notification
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Register the inv.prefix_discovery notification.

    Register the inv.prefix_discovery system notification if it is not defined
    yet.
    """

    aliases = ["main.0041_inv_prefix_discovery_notification"]

    def migrate(self) -> None:
        if (
            self.db.execute(
                "SELECT COUNT(*) FROM main_systemnotification WHERE name=%s",
                ["inv.prefix_discovery"],
            )[0][0]
            == 0
        ):
            self.db.execute(
                "INSERT INTO main_systemnotification(name) VALUES(%s)", ["inv.prefix_discovery"]
            )
