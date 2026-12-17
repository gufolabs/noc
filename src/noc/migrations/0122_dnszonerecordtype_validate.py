# ----------------------------------------------------------------------
# zonerecordtype validation
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the validation field to DNS record types.

    Add the validation field to the dns_dnszonerecordtype table.
    """

    aliases = ["dns.0015_dnszonerecordtype_validate"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnszonerecordtype",
            "validation",
            models.CharField(max_length=256, blank=True, null=True),
        )
