# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the alarm discovery flags to profiles.

    Add the periodic and box discovery alarm flags to managed object profiles.
    """

    aliases = ["sa.0209_managedobjectprofile_periodic_alarms"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_periodic_discovery_alarms",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_alarms",
            models.BooleanField(default=False),
        )
