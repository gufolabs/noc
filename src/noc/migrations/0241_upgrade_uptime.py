# ----------------------------------------------------------------------
# upgrade uptime
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne
from pymongo.errors import BulkWriteError

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the uptime last field to seconds.

    Convert the last field of uptime documents into the last_value duration in
    seconds.
    """

    aliases = ["fm.0042_upgrade_uptime"]

    def migrate(self) -> None:
        db = self.mongo_db
        bulk = [
            UpdateOne(
                {"_id": d["_id"]},
                {"$set": {"last_value": float((d["last"] - d["start"]).total_seconds())}},
            )
            for d in db["noc.fm.uptimes"].find({})
        ]
        if bulk:
            print("Commiting changes to database")
            try:
                db["noc.fm.uptimes"].bulk_write(bulk)
                print("Database has been synced")
            except BulkWriteError as e:
                print(("Bulk write error: '%s'", e.details))
                print("Stopping check")
