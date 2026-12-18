# ----------------------------------------------------------------------
# Remove _legacy_id from resource group
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Clean up legacy resource group markers.

    Remove the legacy id markers from resource group records in MongoDB.
    """

    aliases = ["sa.0187_cleanup_resourcegroup"]

    def migrate(self) -> None:
        db = self.mongo_db
        coll = db["resourcegroups"]
        coll.update_many({"_legacy_id": {"$exists": True}}, {"$unset": {"_legacy_id": ""}})
