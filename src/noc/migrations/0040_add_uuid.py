# ----------------------------------------------------------------------
# Migrate add uuid fild
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import uuid

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign UUIDs to workflow documents.

    Generate and assign a random UUID to every workflow, state, transition and
    wf migration document that does not have one.
    """

    aliases = ["wf.0013_add_uuid"]

    def migrate(self) -> None:
        for coll_name in ["workflows", "states", "transitions", "wfmigrations"]:
            coll = self.mongo_db[coll_name]
            for p in coll.find({}):
                u = uuid.uuid4()
                query = {"_id": p["_id"], "$or": [{"uuid": {"$exists": False}}, {"uuid": ""}]}
                self.mongo_db[coll_name].update_one(query, {"$set": {"uuid": u}})
