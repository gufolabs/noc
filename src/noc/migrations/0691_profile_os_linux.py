# ---------------------------------------------------------------------
# Update Linux profile
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import uuid

# Third-party modules
import bson
from pymongo import DeleteOne, InsertOne

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Merge the Linux profiles into OS.Linux.

    Merge the legacy Linux profiles into a single OS.Linux profile in MongoDB,
    reassigning managed objects, action commands, firmwares, specs and check
    rules.
    """

    aliases = ["sa.0239_profile_os_linux"]

    def migrate(self) -> None:
        db = self.mongo_db
        os_linux_profile = db["noc.profiles"].find_one({"name": "OS.Linux"})
        bulk: list[InsertOne | DeleteOne] = []
        if os_linux_profile:
            os_linux_profile_id = os_linux_profile["_id"]
        else:
            os_linux_profile_id = bson.ObjectId()
            bulk.append(
                InsertOne(
                    {
                        "_id": os_linux_profile_id,
                        "name": "OS.Linux",
                        "uuid": uuid.UUID("ffdf0793-da3c-4f5d-9647-b0f40bad6f53"),
                        "description": None,
                    }
                )
            )
        old_profiles = set()
        for profile in db["noc.profiles"].find({"name": {"$regex": "^Linux.+"}}, {"_id": 1}):
            profile_id = profile["_id"]
            bulk.append(DeleteOne({"_id": profile_id}))
            old_profiles.add(profile_id)
        if old_profiles:
            old_profile_ids = list(old_profiles)
            self.db.execute(
                """
                    UPDATE sa_managedobject
                    SET version = null, profile = %s
                    WHERE profile = ANY(ARRAY[%s]::CHAR(24)[])
                """,
                [str(os_linux_profile_id), [str(x) for x in old_profile_ids]],
            )
            db["noc.actioncommands"].update_many(
                {"profile": {"$in": old_profile_ids}},
                {"$set": {"profile": os_linux_profile_id}},
            )
            db["noc.firmwares"].update_many(
                {"profile": {"$in": old_profile_ids}},
                {"$set": {"profile": os_linux_profile_id}},
            )
            db["noc.specs"].update_many(
                {"profile": {"$in": old_profile_ids}}, {"$set": {"profile": os_linux_profile_id}}
            )
            db["noc.profilecheckrules"].update_many(
                {"profile": {"$in": old_profile_ids}},
                {"$set": {"profile": os_linux_profile_id}},
            )
        if bulk:
            db["noc.profiles"].bulk_write(bulk)
