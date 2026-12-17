# ----------------------------------------------------------------------
# Migrate SLAProbe to workflow
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# Third-party modules
from bson import ObjectId
from pymongo import UpdateMany

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign the SLAProbe Default workflow.

    Assign the SLAProbe Default workflow to all SLA probes and SLA profiles,
    setting the probe state to Ok.
    """

    aliases = ["sla.0005_slaprobe_workflow"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.sla_probes"]
        coll.bulk_write(
            [
                # "Planned"
                UpdateMany({}, {"$set": {"state": ObjectId("607a7e1d3d18d4fb3c12032a")}}),
            ]
        )
        # Service Profile Workflow
        self.mongo_db["noc.sla_profiles"].bulk_write(
            [UpdateMany({}, {"$set": {"workflow": ObjectId("607a7dddff3a857a47600b9b")}})]
        )
