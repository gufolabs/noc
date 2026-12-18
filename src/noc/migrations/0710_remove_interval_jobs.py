# ---------------------------------------------------------------------
# Remove interval jobs
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the interval discovery jobs.

    Remove interval discovery jobs from the pool scheduler collections in
    MongoDB.
    """

    aliases = ["sa.0257_remove_interval_jobs"]

    def migrate(self) -> None:
        mdb = self.mongo_db
        for d in mdb["noc.pools"].find():
            mdb[f"noc.schedules.discovery.{d['name']}"].delete_many(
                {"jcls": "noc.services.discovery.jobs.interval.job.IntervalDiscoveryJob"},
            )
