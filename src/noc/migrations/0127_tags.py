# ----------------------------------------------------------------------
# tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import AutoCompleteTagsField


class Migration(BaseMigration):
    """Add the tags field to DNS zones and records.

    Add the tags field to DNS zones and DNS zone records.
    """

    aliases = ["dns.0020_tags"]
    TAG_MODELS = ["dns_dnszone", "dns_dnszonerecord"]

    def migrate(self) -> None:
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tags", AutoCompleteTagsField(null=True, blank=True))
