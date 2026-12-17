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
    aliases = ["dns.0024_dnsserver_sync_channel"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnsserver",
            "sync_channel",
            models.CharField(max_length=64, blank=True, null=True),
        )
