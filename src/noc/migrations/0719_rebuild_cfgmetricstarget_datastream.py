# ----------------------------------------------------------------------
# Rebuild cfgMetricsTarget Datastream
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# NOC modules
from noc.core.migration.base import BaseMigration

MODEL_IDS = ["sa.ManagedObject", "pm.Agent", "sla.SLAProbe", "inv.Sensor", "inv.CPE"]


class Migration(BaseMigration):
    """Rebuild the metric targets data stream.

    Clear the configured metric targets collection and schedule data stream
    rebuild jobs for metric target models.
    """

    aliases = ["sa.0266_rebuild_cfgmetricstarget_datastream"]

    def migrate(self) -> None:
        self.mongo_db["ds_cfgmetricstarget"].delete_many({})
        for mid in MODEL_IDS:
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
                    "data": {"model_id": mid},
                }
            )
