# ----------------------------------------------------------------------
# Initialize cleanup_metric_is_active field
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the interface metric is_active flag.

    Convert the is_active flag of interface profile metric settings in MongoDB
    into the enable_periodic and enable_box flags.
    """

    aliases = ["inv.0016_cleanup_metric_is_active"]

    def migrate(self) -> None:
        collection = self.mongo_db["noc.interface_profiles"]
        bulk = []
        for ip in collection.find({"metrics.is_active": {"$exists": True}}):
            metrics = []
            if "metrics" not in ip:
                continue  # Not configured
            for metric in ip["metrics"]:
                metric["enable_periodic"] = bool(metric.get("is_active", False))
                metric["enable_box"] = False
                if "is_active" in metric:
                    del metric["is_active"]
                metrics.append(metric)
            bulk.append(UpdateOne({"_id": ip["_id"]}, {"$set": {"metrics": metrics}}))
        if bulk:
            collection.bulk_write(bulk)
