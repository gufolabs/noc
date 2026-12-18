# ----------------------------------------------------------------------
# Add VLAN field to ip.Prefix
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
# from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the VLAN reference to IP prefixes.

    Drop the virtual context column and add the VLAN reference to the IP prefix
    table.
    """

    aliases = ["ip.0048_prefix_vc_vlan"]

    def migrate(self) -> None:
        # Make legacy Address.state_id field nullable
        self.db.execute("ALTER TABLE ip_prefix DROP COLUMN vc_id")
        # Create new Address.state
        self.db.add_column(
            "ip_prefix", "vlan", DocumentReferenceField("vc.VLAN", null=True, blank=True)
        )
