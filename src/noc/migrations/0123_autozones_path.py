# ----------------------------------------------------------------------
# autozones_path
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the autozones_path field to DNS servers.

    Add the autozones_path field to the dns_dnsserver table with the default
    value autozones.
    """

    aliases = ["dns.0016_autozones_path"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnsserver",
            "autozones_path",
            models.CharField(max_length=256, blank=True, null=True, default="autozones"),
        )
