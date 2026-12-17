# ---------------------------------------------------------------------
# Move InterfaceProfile.mac_discovery to .mac_discovery_policy
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the MAC discovery flag with a policy.

    Replace the boolean mac_discovery flag of interface profiles with a
    mac_discovery_policy field.
    """

    aliases = ["inv.0013_interfaceprofile_mac_discovery_policy"]

    def migrate(self) -> None:
        db = self.mongo_db
        coll = db["noc.interface_profiles"]
        for d in list(coll.find({}, {"_id": 1, "mac_discovery": 1})):
            coll.update_many(
                {"_id": d["_id"]},
                {
                    "$set": {"mac_discovery_policy": "e" if d.get("mac_discovery") else "d"},
                    "$unset": {"mac_discovery": 1},
                },
            )
