# ----------------------------------------------------------------------
# Rebuild EventClass Datastream
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rebuild the event class data streams.

    Schedule data stream rebuild jobs for the event class and ignore pattern
    models.
    """

    aliases = ["fm.0060_rebuild_eventclass_datastream"]

    def migrate(self) -> None:
        self.mongo_db["noc.schedules.scheduler"].insert_one(
            {
                "ts": dt.datetime.now().replace(microsecond=0),
                "s": "R",
                "runs": 0,
                "f": 0,
                "o": 0,
                "shard": 0,
                "mruns": 1,
                "jcls": "noc.core.scheduler.calljob.CallJob",
                "key": "noc.main.handlers.rebuild_datastream.generate_changes",
                "data": {"model_id": "fm.EventClass"},
            }
        )
        self.mongo_db["noc.schedules.scheduler"].insert_one(
            {
                "ts": dt.datetime.now().replace(microsecond=0),
                "s": "R",
                "runs": 0,
                "f": 0,
                "o": 0,
                "shard": 0,
                "mruns": 1,
                "jcls": "noc.core.scheduler.calljob.CallJob",
                "key": "noc.main.handlers.rebuild_datastream.generate_changes",
                "data": {"model_id": "fm.IgnorePattern"},
            }
        )
