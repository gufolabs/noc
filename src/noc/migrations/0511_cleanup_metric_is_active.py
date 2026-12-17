# ----------------------------------------------------------------------
# Initialize cleanup_metric_is_active field
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.sa.models.managedobjectprofile import ManagedObjectProfile


class Migration(BaseMigration):
    """Convert the profile metric is_active flag.

    Convert the is_active flag of profile metric settings into the
    enable_periodic and enable_box flags.
    """

    aliases = ["sa.0169_cleanup_metric_is_active"]

    def migrate(self) -> None:
        # Check ManagedObjectProfile in DB
        mop_req = self.db.execute(
            "SELECT count(*) FROM sa_managedobjectprofile where length(metrics) > 6"
        )
        if mop_req[0][0] > 1:
            for mop in ManagedObjectProfile.objects.filter():
                if not mop.metrics:
                    continue
                metrics = []
                for metric in mop.metrics:
                    if not metric:
                        continue
                    metric["enable_periodic"] = bool(metric.get("is_active", False))
                    metric["enable_box"] = False
                    if "is_active" in metric:
                        del metric["is_active"]
                    metrics.append(metric)
                mop.metrics = metrics
                mop.save()
