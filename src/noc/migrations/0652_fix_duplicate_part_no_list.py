# ----------------------------------------------------------------------
# Fix duplicate list on Object part_no
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration

BULK_SIZE = 1000


class Migration(BaseMigration):
    """Fix the doubled part number lists.

    Fix doubly nested part number lists in the data of object records in
    MongoDB.
    """

    aliases = ["inv.0045_fix_duplicate_part_no_list"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.objects"]
        bulk = []
        for row in coll.find({"data.attr": "part_no"}, {"data": 1}):
            for d in row["data"]:
                if (
                    d["attr"] == "part_no"
                    and d["value"]
                    and isinstance(d["value"], list)
                    and isinstance(d["value"][0], list)
                ):
                    d["value"] = d["value"][0]
                    bulk.append(UpdateOne({"_id": row["_id"]}, {"$set": {"data": row["data"]}}))
                    break
            if len(bulk) > BULK_SIZE:
                coll.bulk_write(bulk)
                bulk = []
        if bulk:
            coll.bulk_write(bulk)
