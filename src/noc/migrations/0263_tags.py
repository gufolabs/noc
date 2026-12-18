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
    """Add tags to VRFs, IPv4 blocks and addresses.

    Add the tags field to VRFs, IPv4 blocks and IPv4 addresses.
    """

    aliases = ["ip.0010_tags"]
    TAG_MODELS = ["ip_vrf", "ip_ipv4block", "ip_ipv4address"]

    def migrate(self) -> None:
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tags", AutoCompleteTagsField(null=True, blank=True))
