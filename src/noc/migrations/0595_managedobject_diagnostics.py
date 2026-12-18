# ----------------------------------------------------------------------
# Migrate ManagedObject diagnostics state
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the diagnostics field to managed objects.

    Add the diagnostics JSON field to managed objects.
    """

    aliases = ["sa.0233_managedobject_diagnostics"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject",
            "diagnostics",
            models.JSONField(null=True, blank=True, default=lambda: "{}"),
        )
