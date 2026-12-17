# ----------------------------------------------------------------------
# Convert Notification Group Watch to alarm
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Normalize the watcher key values.

    Normalize the key values of active alarm watchers to strings.
    """

    aliases = ["fm.0062_migrate_notification_group_watch"]

    def migrate(self) -> None:
        bulk = []
        coll = self.mongo_db["noc.alarms.active"]
        for aa in coll.find({"watchers": {"$exists": True}}, {"watchers": 1}):
            watchers = []
            for w in aa.get("watchers", []):
                w["key"] = str(w["key"])
                watchers.append(w)
            if watchers:
                bulk.append(UpdateOne({"_id": aa["_id"]}, {"$set": {"watchers": watchers}}))
        if bulk:
            coll.bulk_write(bulk)
