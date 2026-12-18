# ----------------------------------------------------------------------
# Remove DiscoveryID Duplicated indexes
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove duplicate discovery IDs.

    Remove duplicate discovery id entries per object in MongoDB and rebuild the
    object index.
    """

    aliases = ["inv.0043_remove_discoveryid_dulicates"]

    def migrate(self) -> None:
        collection = self.mongo_db["noc.inv.discovery_id"]
        objects = collection.aggregate(
            [
                {"$group": {"_id": "$object", "count": {"$sum": 1}, "ids": {"$push": "$_id"}}},
                {"$match": {"count": {"$gt": 1}}},
            ],
            allowDiskUse=True,
        )
        ids_to_delete = []
        for o in objects:
            ids_to_delete += o["ids"][1:]
        if ids_to_delete:
            collection.delete_many({"_id": {"$in": ids_to_delete}})
        # rebuild index for `object` field
        idx_info = collection.index_information()
        for idx in idx_info:
            if tuple(k[0] for k in idx_info[idx]["key"]) == ("object",):
                collection.drop_index(idx)
                break
