# ----------------------------------------------------------------------
# Migrate InterfaceProfile threshold profiles
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the status discovery flag to values.

    Convert the boolean status discovery flag of interface profiles in MongoDB
    to the enabled and disabled values.
    """

    aliases = ["inv.0024_interface_profile_status_discovery"]

    def migrate(self) -> None:
        db = self.mongo_db
        # Migrate profiles
        p_coll = db["noc.interface_profiles"]
        p_coll.update_many({"status_discovery": True}, {"$set": {"status_discovery": "e"}})
        p_coll.update_many({"status_discovery": False}, {"$set": {"status_discovery": "d"}})
