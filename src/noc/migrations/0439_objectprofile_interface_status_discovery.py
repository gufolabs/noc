# ----------------------------------------------------------------------
# managedobjectprofile interface_status_discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the interface status discovery to profiles.

    Add the interface status discovery enable flag and interval settings to
    managed object profiles.
    """

    aliases = ["sa.0097_objectprofile_interface_status_discovery"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_interface_status_discovery",
            models.BooleanField(default=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "interface_status_discovery_min_interval",
            models.IntegerField(default=60),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "interface_status_discovery_max_interval",
            models.IntegerField(default=300),
        )
