# ----------------------------------------------------------------------
# managedobjectprofile uptime_discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the uptime discovery settings to profiles.

    Add the uptime discovery enable flag and interval settings to managed
    object profiles.
    """

    aliases = ["sa.0094_objectprofile_uptime_discovery"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_uptime_discovery",
            models.BooleanField(default=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "uptime_discovery_min_interval",
            models.IntegerField(default=60),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "uptime_discovery_max_interval",
            models.IntegerField(default=300),
        )
