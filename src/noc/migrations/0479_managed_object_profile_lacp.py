# ----------------------------------------------------------------------
# managedobjectprofile lacp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the LACP discovery flag to profiles.

    Add the LACP discovery flag to managed object profiles.
    """

    aliases = ["sa.0137_managed_object_profile_lacp"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_lacp",
            models.BooleanField(default=False),
        )
