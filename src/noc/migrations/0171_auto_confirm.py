# ----------------------------------------------------------------------
# Auto confirm
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Initialize the auto_confirm field of maintenance windows.

    Initialize the auto_confirm field of maintenance windows: mark already
    finished ones as completed and enable auto-confirm for the remaining ones.
    """

    aliases = ["maintenance.0002_auto_confirm"]

    def migrate(self) -> None:
        db = self.mongo_db
        now = dt.datetime.now()
        db.noc.maintenance.update_many(
            {"is_completed": False, "auto_confirm": {"$exists": False}, "stop": {"$lte": now}},
            {"$set": {"is_completed": True}},
        )

        db.noc.maintenance.update_many(
            {"is_completed": False, "auto_confirm": {"$exists": False}, "stop": {"$gte": now}},
            {"$set": {"auto_confirm": True}},
        )
