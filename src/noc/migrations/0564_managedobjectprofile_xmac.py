# ----------------------------------------------------------------------
# ManagedObjectProfile.enable_box_discovery_xmac
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the extended MAC discovery flag.

    Add the extended MAC box discovery flag to managed object profiles.
    """

    aliases = ["sa.0202_managedobjectprofile_xmac"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_xmac",
            models.BooleanField(default=False),
        )
