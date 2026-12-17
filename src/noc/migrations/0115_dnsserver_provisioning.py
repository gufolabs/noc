# ----------------------------------------------------------------------
# dnsserver provisioning
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the provisioning command to DNS servers.

    Add the provisioning command field to DNS servers with a default rsync
    command.
    """

    aliases = ["dns.0008_dnsserver_provisioning"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnsserver",
            "provisioning",
            models.CharField(max_length=128, blank=True, null=True),
        )
        self.db.execute(
            "UPDATE dns_dnsserver SET provisioning=%s", ["%(rsync)s -av --delete * /tmp/dns"]
        )
