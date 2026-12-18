# ----------------------------------------------------------------------
# managedobjectprofile udld
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the UDLD discovery settings to profiles.

    Add the UDLD discovery enable flag and interval settings to managed object
    profiles.
    """

    aliases = ["sa.0059_managed_object_profile_udld"]
    d_types = ["udld"]

    def migrate(self) -> None:
        for d in self.d_types:
            self.db.add_column(
                "sa_managedobjectprofile",
                f"enable_{d}_discovery",
                models.BooleanField(default=True),
            )
            self.db.add_column(
                "sa_managedobjectprofile",
                f"{d}_discovery_min_interval",
                models.IntegerField(default=600),
            )
            self.db.add_column(
                "sa_managedobjectprofile",
                f"{d}_discovery_max_interval",
                models.IntegerField(default=86400),
            )
