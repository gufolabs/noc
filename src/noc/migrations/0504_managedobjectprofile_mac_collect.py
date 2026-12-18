# ----------------------------------------------------------------------
# Add ManagedObjectProfile.mac_collect_* fields
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the MAC collection flags to profiles.

    Add the MAC collection source flags to managed object profiles.
    """

    aliases = ["sa.0162_managedobjectprofile_mac_collect"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile", "mac_collect_all", models.BooleanField(default=False)
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "mac_collect_interface_profile",
            models.BooleanField(default=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile", "mac_collect_management", models.BooleanField(default=False)
        )
        self.db.add_column(
            "sa_managedobjectprofile", "mac_collect_multicast", models.BooleanField(default=False)
        )
        self.db.add_column(
            "sa_managedobjectprofile", "mac_collect_vcfilter", models.BooleanField(default=False)
        )
