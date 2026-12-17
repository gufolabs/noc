# ----------------------------------------------------------------------
# Create sa_managedobjectprofjle.enable_periodic_metrics
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the box metrics discovery flag to profiles.

    Add the box metrics discovery flag to managed object profiles.
    """

    aliases = ["sa.0156_managed_object_profile_box_metrics"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_metrics",
            models.BooleanField(default=False),
        )
