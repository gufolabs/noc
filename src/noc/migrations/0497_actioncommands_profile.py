# ----------------------------------------------------------------------
# actioncommands
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the action command profiles to references.

    Convert the profile names of action commands in MongoDB to profile record
    references.
    """

    aliases = ["sa.0155_actioncommands_profile"]

    def migrate(self) -> None:
        # Get profile record mappings
        pcoll = self.mongo_db["noc.profiles"]
        acoll = self.mongo_db["noc.actioncommands"]
        pmap = {}  # name -> id
        for d in pcoll.find({}, {"_id": 1, "name": 1}):
            pmap[d["name"]] = d["_id"]
        # Update
        for p in pmap:
            acoll.update_many({"profile": p}, {"$set": {"profile": pmap[p]}})
