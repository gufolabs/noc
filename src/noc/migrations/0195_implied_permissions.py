# ----------------------------------------------------------------------
# implied permissions
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add implied permissions to permissions.

    Add the implied permissions field to the main_permission table.
    """

    aliases = ["main.0039_implied_permissions"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_permission",
            "implied",
            models.CharField(max_length=256, null=True, blank=True),
        )
