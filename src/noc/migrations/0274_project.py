# ---------------------------------------------------------------------
# VRF, Prefix, Address .project field
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the project field to VRFs, prefixes and addresses.

    Add the project field to VRFs, prefixes and addresses.
    """

    aliases = ["ip.0021_project"]

    def migrate(self) -> None:
        self.db.add_column(
            "ip_vrf",
            "project",
            models.CharField(max_length=256, null=True, blank=True, db_index=True),
        )
        self.db.add_column(
            "ip_prefix",
            "project",
            models.CharField(max_length=256, null=True, blank=True, db_index=True),
        )
        self.db.add_column(
            "ip_address",
            "project",
            models.CharField(max_length=256, null=True, blank=True, db_index=True),
        )
