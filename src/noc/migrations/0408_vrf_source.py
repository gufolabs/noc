# ----------------------------------------------------------------------
# VRF.source
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the source field to VRFs.

    Add the source origin field to VRFs.
    """

    aliases = ["ip.0041_vrf_source"]

    def migrate(self) -> None:
        self.db.add_column(
            "ip_vrf",
            "source",
            models.CharField(
                max_length=1,
                choices=[("M", "Manual"), ("i", "Interface"), ("m", "MPLS")],
                null=False,
                blank=False,
                default="M",
            ),
        )
