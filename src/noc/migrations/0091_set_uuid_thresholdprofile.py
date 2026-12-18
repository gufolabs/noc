# ---------------------------------------------------------------------
# Set ThresholdProfiles uuid
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import uuid

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign UUIDs to threshold profiles.

    Assign random UUIDs to threshold profiles that do not have one.
    """

    aliases = ["pm.0010_set_uuid_thresholdprofile"]

    def migrate(self) -> None:
        thps = self.mongo_db["thresholdprofiles"]
        for thp in thps.find({"uuid": {"$exists": False}}):
            u = uuid.uuid4()
            thps.update_one({"_id": thp["_id"]}, {"$set": {"uuid": u}})
