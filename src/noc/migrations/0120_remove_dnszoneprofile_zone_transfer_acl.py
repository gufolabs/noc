# ----------------------------------------------------------------------
# remove zone_transfer_acl
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the zone_transfer_acl field.

    Remove the obsolete zone_transfer_acl field from DNS zone profiles.
    """

    aliases = ["dns.0013_remove_dnszoneprofile_zone_transfer_acl"]

    def migrate(self) -> None:
        self.db.delete_column("dns_dnszoneprofile", "zone_transfer_acl")
