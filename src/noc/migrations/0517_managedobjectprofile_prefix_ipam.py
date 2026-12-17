# ----------------------------------------------------------------------
# managedobjectprofile prefix ipam
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the prefix IPAM settings to profiles.

    Add per-source prefix profile references to managed object profiles.
    """

    aliases = ["sa.0175_managedobjectprofile_prefix_ipam"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "prefix_profile_interface",
            DocumentReferenceField("ip.PrefixProfile", null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "prefix_profile_neighbor",
            DocumentReferenceField("ip.PrefixProfile", null=True, blank=True),
        )
