# ----------------------------------------------------------------------
# managedobjectprofile id discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ID discovery settings to profiles.

    Add the ID discovery enable flag and interval settings to managed object
    profiles.
    """

    aliases = ["sa.0054_object_profile_id_discovery"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_id_discovery",
            models.BooleanField(default=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "id_discovery_min_interval",
            models.IntegerField(default=600),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "id_discovery_max_interval",
            models.IntegerField(default=86400),
        )
