# ----------------------------------------------------------------------
# managedobjectprofile enable_box_discovery_profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the box profile discovery flag.

    Add the enable_box_discovery_profile flag to managed object profiles.
    """

    aliases = ["sa.0107_managed_object_profile_profile"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_profile",
            models.BooleanField(default=True),
        )
