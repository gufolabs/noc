# ----------------------------------------------------------------------
# managedobjectprofile check_link interval
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the check_link_interval setting to profiles.

    Add the check_link_interval setting to managed object profiles.
    """

    aliases = ["sa.0085_managedobjectprofile_check_link_interval"]

    def migrate(self) -> None:
        # Alter sa_managedobjectprofile
        self.db.add_column(
            "sa_managedobjectprofile",
            "check_link_interval",
            models.CharField(max_length=256, blank=True, null=True, default=",60"),
        )
