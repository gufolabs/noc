# ---------------------------------------------------------------------
# Migrate SLA Probe service to Service
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration

BULK = 1000


class Migration(BaseMigration):
    """Set the SLA probe references on services.

    Set the SLA probe reference on services in MongoDB from the legacy SLA
    probe service field and unset it.
    """

    aliases = ["sa.0263_service_set_sla_probe"]

    def migrate(self) -> None:
        svc = self.mongo_db["noc.services"]
        bulk = []
        # SLA Probes
        for row in self.mongo_db["noc.sla_probes"].find(
            {"service": {"$ne": None, "$exists": True}}, {"service": 1}
        ):
            bulk.append(UpdateOne({"_id": row["service"]}, {"$set": {"sla_probe": row["_id"]}}))
            if len(bulk) > BULK:
                svc.bulk_write(bulk)
                bulk = []
        if bulk:
            svc.bulk_write(bulk)
        self.mongo_db["noc.sla_probes"].update_many({}, {"$unset": {"service": 1}})
