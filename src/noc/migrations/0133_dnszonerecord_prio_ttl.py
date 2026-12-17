# ----------------------------------------------------------------------
# dnszonerecord priority ttl
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add priority and ttl to DNS zone records.

    Add the priority and ttl fields to the dns_dnszonerecord table.
    """

    aliases = ["dns.0026_dnszonerecord_prio_ttl"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnszonerecord", "priority", models.IntegerField(null=True, blank=True)
        )
        self.db.add_column("dns_dnszonerecord", "ttl", models.IntegerField(null=True, blank=True))
