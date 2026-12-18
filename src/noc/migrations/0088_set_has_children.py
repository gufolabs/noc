# ----------------------------------------------------------------------
# set has children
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
    """Set the has_children flag on metrics.

    Set the has_children flag on metric documents based on their names in the
    noc.ts.metrics collection.
    """

    aliases = ["pm.0007_set_has_children"]

    def migrate(self) -> None:
        db = self.mongo_db
        metrics = db["noc.ts.metrics"]
        has_children = {}
        for m in metrics.find({}).sort("name", 1):
            has_children[m["name"]] = False
            if "." in m["name"]:
                parent = ".".join(m["name"].split(".")[:-1])
                has_children[parent] = True
        if has_children:
            bulk = [
                UpdateOne({"name": name}, {"$set": {"has_children": has_children[name]}})
                for name in has_children
            ]
            if bulk:
                print("Commiting changes to database")
                try:
                    metrics.bulk_write(bulk)
                    print("Database has been synced")
                except BulkWriteError as e:
                    print(("Bulk write error: '%s'", e.details))
                    print("Stopping check")
