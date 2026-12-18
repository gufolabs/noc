# ----------------------------------------------------------------------
# dnszone paid_till
# ----------------------------------------------------------------------
# Copyright (C) 2009-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the paid_till field to DNS zones.

    Add the paid_till field to the dns_dnszone table.
    """

    aliases = ["dns.0017_dnszone_paid_till"]

    def migrate(self) -> None:
        self.db.add_column("dns_dnszone", "paid_till", models.DateField(null=True, blank=True))
