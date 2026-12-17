# ----------------------------------------------------------------------
# Delete MX routes for notification type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import DeleteMany

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the notification type routes.

    Remove the notification type message routes and their configuration entries
    from MongoDB.
    """

    aliases = ["main.0066_default_mx_senders"]

    def migrate(self) -> None:
        mr_coll = self.mongo_db["messageroutes"]
        cfg_coll = self.mongo_db["ds_cfgmxroute"]
        routes = [r["_id"] for r in mr_coll.find({"type": "notification"}, {"_id": 1})]
        if routes:
            mr_coll.bulk_write([DeleteMany({"_id": {"$in": routes}})])
            cfg_coll.bulk_write([DeleteMany({"_id": {"$in": [str(r) for r in routes]}})])
