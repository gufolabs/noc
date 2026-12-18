# ---------------------------------------------------------------------
# Migrate SLA Probe service to Service
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the instance settings to a list.

    Convert the single instance policy settings of service profiles into a list
    in MongoDB.
    """

    aliases = ["sa.0264_service_profile_instance_settings_to_list"]

    def migrate(self) -> None:
        bulk = []
        coll = self.mongo_db["noc.serviceprofiles"]
        # SLA Probes
        bulk.extend(
            UpdateOne(
                {"_id": row["_id"]},
                {"$set": {"instance_settings": [row["instance_policy_settings"]]}},
            )
            for row in coll.find(
                {"instance_policy_settings": {"$ne": None, "$exists": True}},
                {"instance_policy_settings": 1},
            )
        )
        if bulk:
            coll.bulk_write(bulk)
        # self.mongo_db["noc.sla_probes"].update_many({}, {"$unset": {"service": 1}})
