# ----------------------------------------------------------------------
# Optionally Organization and RIR on AS Model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC module
# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the AS fields optional.

    Make the organisation, RIR and description columns of the AS table optional
    and set defaults on AS profiles in MongoDB.
    """

    aliases = ["peer.0047_asn_optional_rir"]

    def migrate(self) -> None:
        for col in ["organisation_id", "rir_id", "description"]:
            self.db.execute(f"ALTER TABLE peer_as ALTER {col} DROP NOT NULL")
        # Set Exists AS Profile set default
        self.mongo_db["asprofiles"].update_many(
            {}, {"$set": {"gen_rpsl": True, "validation_policy": "S"}}
        )
