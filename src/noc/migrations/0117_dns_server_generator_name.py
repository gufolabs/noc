# ----------------------------------------------------------------------
# dnsserver generator_name
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the generator_name field to DNS servers.

    Add the generator_name field to DNS servers with the default value BINDv9.
    """

    aliases = ["dns.0010_dns_server_generator_name"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnsserver",
            "generator_name",
            models.CharField(max_length=32, default="BINDv9"),
        )
        self.db.execute("UPDATE dns_dnsserver SET generator_name=%s", ["BINDv9"])
