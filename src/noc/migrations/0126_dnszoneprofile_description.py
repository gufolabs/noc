# ----------------------------------------------------------------------
# dnszoneprofile description
# ----------------------------------------------------------------------
# Copyright (C) 2009-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the description field to DNS zone profiles.

    Add the description field to the dns_dnszoneprofile table.
    """

    aliases = ["dns.0019_dnszoneprofile_description"]

    def migrate(self) -> None:
        self.db.add_column(
            "dns_dnszoneprofile",
            "description",
            models.TextField(blank=True, null=True),
        )
