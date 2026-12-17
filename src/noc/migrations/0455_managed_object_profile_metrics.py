# ----------------------------------------------------------------------
# managedobjectprofile metrics
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the periodic metrics discovery to profiles.

    Add the periodic metrics discovery flag to managed object profiles.
    """

    aliases = ["sa.0113_managed_object_profile_metrics"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_periodic_discovery_metrics",
            models.BooleanField(default=False),
        )
