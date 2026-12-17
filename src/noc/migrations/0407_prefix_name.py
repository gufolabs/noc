# ----------------------------------------------------------------------
# Prefix.name
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the name field to IP prefixes.

    Add the name field to IP prefixes.
    """

    aliases = ["ip.0040_prefix_name"]

    def migrate(self) -> None:
        self.db.add_column(
            "ip_prefix", "name", models.CharField(max_length=255, null=True, blank=True)
        )
