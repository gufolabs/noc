# ----------------------------------------------------------------------
# dnsserver sync_channel
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the sync_channel field to DNS servers.

    Add the sync_channel field to the dns_dnsserver table.
    """

    aliases = ["dns.0024_dnsserver_sync_channel"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnsserver",
            "sync_channel",
            models.CharField(max_length=64, blank=True, null=True),
        )
