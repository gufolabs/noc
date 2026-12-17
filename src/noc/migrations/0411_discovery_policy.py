# ----------------------------------------------------------------------
# *.*_discovery_policy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the IP discovery flag with policies.

    Replace the IP discovery flag of prefixes with separate prefix and address
    discovery policies that can follow the profile default.
    """

    aliases = ["ip.0044_discovery_policy"]

    def migrate(self) -> None:
        self.db.delete_column("ip_prefix", "enable_ip_discovery")
        self.db.add_column(
            "ip_prefix",
            "prefix_discovery_policy",
            models.CharField(
                max_length=1,
                choices=[("P", "Profile"), ("E", "Enable"), ("D", "Disable")],
                default="P",
                blank=False,
                null=False,
            ),
        )
        self.db.add_column(
            "ip_prefix",
            "address_discovery_policy",
            models.CharField(
                max_length=1,
                choices=[("P", "Profile"), ("E", "Enable"), ("D", "Disable")],
                default="P",
                blank=False,
                null=False,
            ),
        )
