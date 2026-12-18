# ----------------------------------------------------------------------
# Drop old maintenance
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy maintenance collections.

    Drop the legacy maintenance and maintenance type collections from MongoDB.
    """

    aliases = ["maintenance.0001_drop_old_maintenance"]

    def migrate(self) -> None:
        db = self.mongo_db
        lc = db.list_collection_names()
        # Drop maintenance
        if "noc.maintenancetype" in lc:
            db.drop_collection("noc.maintainancetype")
        if "noc.maintenance" in lc:
            db.drop_collection("noc.maintainance")
