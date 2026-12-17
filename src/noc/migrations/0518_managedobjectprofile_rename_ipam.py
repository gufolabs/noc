# ----------------------------------------------------------------------
# Rename fields
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the IPAM flags to the neighbor variants.

    Rename the address and prefix discovery flags of managed object profiles to
    the neighbor variants.
    """

    aliases = ["sa.0176_managedobjectprofile_rename_ipam"]

    def migrate(self) -> None:
        self.db.execute(
            """
          ALTER TABLE sa_managedobjectprofile
          RENAME enable_box_discovery_address
          TO enable_box_discovery_address_neighbor"""
        )
        self.db.execute(
            """
          ALTER TABLE sa_managedobjectprofile
          RENAME enable_box_discovery_prefix
          TO enable_box_discovery_prefix_neighbor"""
        )
