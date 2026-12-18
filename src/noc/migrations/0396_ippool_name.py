# ---------------------------------------------------------------------
# ippool name
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the name field to IPv4 pools.

    Add the name field to IPv4 address pools.
    """

    aliases = ["ip.0029_ippool_name"]

    def migrate(self) -> None:
        self.db.add_column("ip_ippool", "name", models.CharField(max_length=64, default="default"))
