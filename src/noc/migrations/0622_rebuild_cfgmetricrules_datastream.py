# ----------------------------------------------------------------------
# Rebuild cfgMetricsRule Datastream
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rebuild the config metric rules data stream.

    Clear the configuration metric rules collection and schedule a data stream
    rebuild job for metric rules.
    """

    aliases = ["pm.0015_rebuild_cfgmetricrules_datastream"]

    def migrate(self) -> None:
        self.mongo_db["cfgmetricrules"].delete_many({})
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
                "data": {"model_id": "pm.MetricRule"},
            }
        )
