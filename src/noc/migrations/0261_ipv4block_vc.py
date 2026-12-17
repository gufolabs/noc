# ----------------------------------------------------------------------
# ipv4block vc
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add a virtual carrier reference to IPv4 blocks.

    Add a virtual carrier reference to IPv4 blocks.
    """

    aliases = ["ip.0008_ipv4block_vc"]

    def migrate(self) -> None:
        VC = self.db.mock_model(model_name="VC", db_table="vc_vc")
        self.db.add_column(
            "ip_ipv4block",
            "vc",
            models.ForeignKey(VC, null=True, blank=True, on_delete=models.CASCADE),
        )
