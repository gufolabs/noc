# ---------------------------------------------------------------------
# prefix ip discovery
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the IP discovery flag to prefixes.

    Add the enable_ip_discovery inheritance flag to IP prefixes.
    """

    aliases = ["ip.0026_prefix_ip_discovery"]

    def migrate(self) -> None:
        self.db.add_column(
            "ip_prefix",
            "enable_ip_discovery",
            models.CharField(
                max_length=1,
                choices=[("I", "Inherit"), ("E", "Enable"), ("D", "Disable")],
                default="I",
                blank=False,
                null=False,
            ),
        )
