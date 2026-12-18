# ----------------------------------------------------------------------
# Migrate status_change_notification reference field to string
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateMany

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Enable the interface status change notifications.

    Enable the status change notification on all interface profiles in MongoDB.
    """

    aliases = ["inv.0027_status_change_notification_type"]

    def migrate(self) -> None:
        l_coll = self.mongo_db["noc.interface_profiles"]
        l_coll.bulk_write(
            [
                UpdateMany(
                    {"status_change_notification": {"$exists": True}},
                    {"$set": {"status_change_notification": "e"}},
                )
            ]
        )
