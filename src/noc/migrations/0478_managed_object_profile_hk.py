# ----------------------------------------------------------------------
# managedobjectprofile hk
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the home key discovery to profiles.

    Add the MAC and home-key discovery flags and the home-key handler to
    managed object profiles.
    """

    aliases = ["sa.0136_managed_object_profile_hk"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_mac",
            models.BooleanField(default=False),
        )

        self.db.add_column(
            "sa_managedobjectprofile", "enable_box_discovery_hk", models.BooleanField(default=False)
        )

        self.db.add_column(
            "sa_managedobjectprofile",
            "hk_handler",
            models.CharField(max_length=255, null=True, blank=True),
        )
