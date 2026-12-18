# ----------------------------------------------------------------------
# managedobjectprofile weight
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the weight to profiles and drop link checks.

    Add the weight setting to managed object profiles and drop the
    check_link_interval and down_severity columns.
    """

    aliases = ["sa.0119_managed_object_profile_weight"]

    def migrate(self) -> None:
        self.db.add_column("sa_managedobjectprofile", "weight", models.IntegerField(default=0))
        self.db.delete_column("sa_managedobjectprofile", "check_link_interval")
        self.db.delete_column("sa_managedobjectprofile", "down_severity")
