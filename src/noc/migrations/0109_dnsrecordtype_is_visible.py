# ----------------------------------------------------------------------
# zonerecordtype is visible
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the is_visible flag to DNS record types.

    Add the is_visible flag to the dns_dnszonerecordtype table.
    """

    aliases = ["dns.0002_dnsrecordtype_is_visible"]

    def migrate(self) -> None:
        self.db.add_column("dns_dnszonerecordtype", "is_visible", models.BooleanField(default=True))
