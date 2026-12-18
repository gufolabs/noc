# ----------------------------------------------------------------------
# managedobjectprofile caps discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the caps discovery settings to profiles.

    Add the capabilities discovery enable flag and interval settings to managed
    object profiles.
    """

    aliases = ["sa.0090_objectprofile_caps_discovery"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_caps_discovery",
            models.BooleanField(default=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "caps_discovery_min_interval",
            models.IntegerField(default=600),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "caps_discovery_max_interval",
            models.IntegerField(default=86400),
        )
