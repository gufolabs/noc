# ----------------------------------------------------------------------
# managedobjectprofile profile sla
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the SLA discovery flag to profiles.

    Add the SLA box discovery flag to managed object profiles.
    """

    aliases = ["sa.0128_managed_object_profile_sla"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_sla",
            models.BooleanField(default=False),
        )
