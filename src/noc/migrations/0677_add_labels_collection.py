# ----------------------------------------------------------------------
# Migrate add uuid fild
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import uuid

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration

MONGO_CHUNK = 500


class Migration(BaseMigration):
    aliases = ["main.0070_add_labels_collection"]

    def migrate(self) -> None:
        coll = self.mongo_db["labels"]
        updates = []
        for d in coll.find({"uuid": {"$exists": False}}, {"_id": 1}):
            u = uuid.uuid4()
            updates.append(UpdateOne({"_id": d["_id"]}, {"$set": {"uuid": u}}))
            if len(updates) >= MONGO_CHUNK:
                coll.bulk_write(updates)
                updates = []
        if updates:
            coll.bulk_write(updates)
