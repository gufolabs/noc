# ---------------------------------------------------------------------
# Run calculate cfgTarget datastream
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Schedule the configured targets rebuild.

    Schedule a delayed data stream rebuild job for the configured targets.
    """

    aliases = ["sa.0255_ds_cfgtarget_datastream"]

    def migrate(self) -> None:
        scheduler = self.mongo_db["noc.schedules.scheduler"]
        ts = dt.datetime.now() + dt.timedelta(minutes=20)
        scheduler.insert_one(
            {
                # "_id": ObjectId("6611715d0ece48259377c39c"),
                "s": "W",
                "runs": 0,
                "f": 0,
                "o": 0,
                "shard": None,
                "key": "noc.fixes.fix_rebuild_datastream.fix",
                "jcls": "noc.core.scheduler.calljob.CallJob",
                "ts": ts,
            }
        )
