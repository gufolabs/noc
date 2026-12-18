# ----------------------------------------------------------------------
# managedobjectprofile nri
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the NRI discovery flag to profiles.

    Add the NRI box discovery flag to managed object profiles.
    """

    aliases = ["sa.0116_managed_object_profile_nri"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_nri",
            models.BooleanField(default=False),
        )
