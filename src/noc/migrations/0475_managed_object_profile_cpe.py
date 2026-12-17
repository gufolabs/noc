# ----------------------------------------------------------------------
# managedobjectprofile cpe
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the CPE discovery settings to profiles.

    Add the CPE discovery settings to managed object profiles.
    """

    aliases = ["sa.0133_managed_object_profile_cpe"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_cpe",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "cpe_segment_policy",
            models.CharField(
                max_length=1,
                choices=[("C", "From controller"), ("L", "From linked object")],
                default="C",
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "cpe_cooldown",
            models.IntegerField(default=0),
        )
