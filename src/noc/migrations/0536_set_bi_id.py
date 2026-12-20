# ----------------------------------------------------------------------
# Initialize bi_id field
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import bson
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.mixins.bi.base import bi_hash

MONGO_CHUNK = 500


class Migration(BaseMigration):
    """Initialize bi_id values on inv collections.

    Initialize bi_id values for the inv MongoDB collections.
    """

    aliases = ["inv.0015_set_bi_id"]

    def migrate(self) -> None:
        # Update mongodb collections
        mdb = self.mongo_db
        for coll_name in [
            "noc.firmwares",
            "noc.interface_profiles",
            "noc.networksegments",
            "noc.networksegmentprofiles",
            "noc.objects",
            "noc.platforms",
            "noc.vendors",
            "technologies",
        ]:
            coll = mdb[coll_name]
            updates = []
            for d in coll.find({"bi_id": {"$exists": False}}, {"_id": 1}):
                updates.append(
                    UpdateOne({"_id": d["_id"]}, {"$set": {"bi_id": bson.Int64(bi_hash(d["_id"]))}})
                )
                if len(updates) >= MONGO_CHUNK:
                    coll.bulk_write(updates)
                    updates = []
            if updates:
                coll.bulk_write(updates)
