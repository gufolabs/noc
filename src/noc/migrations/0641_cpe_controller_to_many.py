# ----------------------------------------------------------------------
# Migrate CPE.controller to controllers threshold profiles
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from contextlib import suppress

# Third-party modules
from pymongo import UpdateOne
from pymongo.errors import OperationFailure

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the CPE controller to a list.

    Convert the single controller reference of CPE records in MongoDB into a
    list of controller assignments.
    """

    aliases = ["inv.0034_cpe_controller_to_many"]

    def migrate(self) -> None:
        db = self.mongo_db
        # Migrate profiles
        cpe_coll = db["cpes"]
        with suppress(OperationFailure):
            cpe_coll.drop_index("controller_1_local_id_1")
        bulk = []
        # DropIndex
        for cpe in cpe_coll.find({"controller": {"$exists": True}}):
            bulk += [
                UpdateOne(
                    {"_id": cpe["_id"]},
                    {
                        "$set": {
                            "controllers": [
                                {
                                    "managed_object": cpe["controller"],
                                    "local_id": cpe["local_id"],
                                    "interface": cpe.get("interface"),
                                    "is_active": True,
                                }
                            ]
                        }
                    },
                ),
                UpdateOne(
                    {"_id": cpe["_id"]},
                    {"$unset": {"controller": 1, "local_id": 1, "interface": 1}},
                ),
            ]
            if len(bulk) > 500:
                cpe_coll.bulk_write(bulk)
                bulk = []
        if bulk:
            cpe_coll.bulk_write(bulk)
