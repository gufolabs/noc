# ----------------------------------------------------------------------
# Migrate ManagedObject Affected Maintenances
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the affected maintenances field.

    Add the affected maintenances JSON field to managed objects.
    """

    aliases = ["sa.0231_managedobject_affected_maintenances"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject",
            "affected_maintenances",
            models.JSONField(null=True, blank=True, default=lambda: "{}"),
        )
