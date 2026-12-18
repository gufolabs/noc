# ----------------------------------------------------------------------
# profilecheckrules
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the check rule profiles to references.

    Convert the profile names of profile check rules in MongoDB to profile
    record references.
    """

    aliases = ["sa.0154_profilecheckrule_profile"]

    def migrate(self) -> None:
        # Get profile record mappings
        pcoll = self.mongo_db["noc.profiles"]
        pcrcoll = self.mongo_db["noc.profilecheckrules"]
        pmap = {}  # name -> id
        for d in pcoll.find({}, {"_id": 1, "name": 1}):
            pmap[d["name"]] = d["_id"]
        # Update
        for p in pmap:
            pcrcoll.update_many({"profile": p}, {"$set": {"profile": pmap[p]}})
