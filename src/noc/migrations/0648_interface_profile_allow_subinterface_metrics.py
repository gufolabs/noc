# ----------------------------------------------------------------------
# Rename InterfaceProfile.container to parent
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the subinterface metrics flag with a policy.

    Replace the allow_subinterface_metrics flag of interface profiles in
    MongoDB with the subinterface apply policy value.
    """

    aliases = ["inv.0041_interface_profile_allow_subinterface_metrics"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.interface_profiles"]
        coll.update_many(
            {"allow_subinterface_metrics": True}, {"$set": {"subinterface_apply_policy": "I"}}
        )
