# ----------------------------------------------------------------------
# version inventory notification
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Register the sa.version_inventory notification.

    Register the sa.version_inventory system notification if it is not defined
    yet.
    """

    aliases = ["main.0029_version_inventory_notification"]

    def migrate(self) -> None:
        if (
            self.db.execute(
                "SELECT COUNT(*) FROM main_systemnotification WHERE name=%s",
                ["sa.version_inventory"],
            )[0][0]
            == 0
        ):
            self.db.execute(
                "INSERT INTO main_systemnotification(name) VALUES(%s)", ["sa.version_inventory"]
            )
