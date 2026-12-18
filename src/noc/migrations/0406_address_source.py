# ----------------------------------------------------------------------
# Address/Prefix.source
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the source fields to prefixes and addresses.

    Add the source origin field to prefixes and addresses and the subinterface
    field to addresses.
    """

    aliases = ["ip.0039_address_source"]

    def migrate(self) -> None:
        self.db.add_column(
            "ip_prefix",
            "source",
            models.CharField(
                max_length=1,
                choices=[("M", "Manual"), ("i", "Interface"), ("n", "Neighbor")],
                null=False,
                blank=False,
                default="M",
            ),
        )
        self.db.add_column(
            "ip_address",
            "source",
            models.CharField(
                max_length=1,
                choices=[
                    ("M", "Manual"),
                    ("i", "Interface"),
                    ("m", "Management"),
                    ("n", "Neighbor"),
                ],
                null=False,
                blank=False,
                default="M",
            ),
        )
        self.db.add_column(
            "ip_address",
            "subinterface",
            models.CharField(max_length=128, null=True, blank=True),
        )
