# ----------------------------------------------------------------------
# Migrate ManagedObjectProfile Metrics Field
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pickle import loads

# Third-party modules
import orjson
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the profile metrics to JSONB.

    Convert the metrics field of managed object profiles from a pickled bytea
    column to a JSONB column.
    """

    aliases = ["sa.0229_managedobjectprofile_metrics_jsonb"]

    def migrate(self) -> None:
        object_metric_map = {}

        for o_id, metrics in self.db.execute("SELECT id,metrics FROM sa_managedobjectprofile"):
            if not metrics:
                continue
            metrics = loads(metrics)
            if not metrics:
                continue
            object_metric_map[o_id] = orjson.dumps(metrics)
        self.db.delete_column("sa_managedobjectprofile", "metrics")
        self.db.add_column(
            "sa_managedobjectprofile",
            "metrics",
            models.JSONField(null=True, blank=True, default=lambda: "[]"),
        )
        for mop_id in object_metric_map:
            self.db.execute(
                """UPDATE sa_managedobjectprofile SET metrics = %s::jsonb WHERE id = %s""",
                [object_metric_map[mop_id].decode(), mop_id],
            )
