# ----------------------------------------------------------------------
# object data
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import InsertOne
from pymongo.errors import BulkWriteError

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Copy uplinks to the object data collection.

    Copy the uplinks data from the object uplinks collection into the object
    data collection in MongoDB.
    """

    aliases = ["sa.0139_object_data"]

    def migrate(self) -> None:
        uc = self.mongo_db["noc.objectuplinks"]
        dc = self.mongo_db["noc.objectdata"]
        bulk = [InsertOne({"_id": d["_id"], "uplinks": d.get("uplinks", [])}) for d in uc.find()]
        if bulk:
            print("Commiting changes to database")
            try:
                dc.bulk_write(bulk)
                print("Database has been synced")
            except BulkWriteError as e:
                print(("Bulk write error: '%s'", e.details))
                print("Stopping check")
