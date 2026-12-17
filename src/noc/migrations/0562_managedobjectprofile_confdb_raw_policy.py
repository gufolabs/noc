# ----------------------------------------------------------------------
# ManagedObjectProfile confdb raw policy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ConfDB raw collection policy.

    Add the ConfDB raw collection policy to managed object profiles and managed
    objects.
    """

    aliases = ["sa.0200_managedobjectprofile_confdb_raw_policy"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "confdb_raw_policy",
            models.CharField(
                max_length=1,
                choices=[("D", "Disable"), ("E", "Enable")],
                default="D",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "confdb_raw_policy",
            models.CharField(
                max_length=1,
                choices=[("P", "Profile"), ("D", "Disable"), ("E", "Enable")],
                default="P",
            ),
        )
