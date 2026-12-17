# ----------------------------------------------------------------------
# NRI discovery settings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the NRI port and service discovery flags.

    Add the NRI port map and service discovery flags to managed object
    profiles.
    """

    aliases = ["sa.0178_managedobjectprofile_nri"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_nri_portmap",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_nri_service",
            models.BooleanField(default=False),
        )
