# ----------------------------------------------------------------------
# managedobjectprofile ndp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the NDP discovery flags to profiles.

    Add the Huawei and Mikrotik NDP discovery flags to managed object profiles.
    """

    aliases = ["sa.0131_managed_object_profile_ndp"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_huawei_ndp",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_mikrotik_ndp",
            models.BooleanField(default=False),
        )
