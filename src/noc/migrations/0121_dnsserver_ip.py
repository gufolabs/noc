# ----------------------------------------------------------------------
# dnsserver ip
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ip field to DNS servers.

    Add the ip field to the dns_dnsserver table.
    """

    aliases = ["dns.0014_dnsserver_ip"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnsserver",
            "ip",
            models.GenericIPAddressField(null=True, blank=True, protocol="IPv4"),
        )
