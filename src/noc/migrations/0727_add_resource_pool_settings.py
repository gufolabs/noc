# ----------------------------------------------------------------------
# Add pools to IP Prefix Model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the pool settings to IP prefixes.

    Add the pools and default address profile fields to IP prefixes and the
    allocated user field to IP addresses.
    """

    aliases = ["ip.0050_add_resource_pool_settings"]

    def migrate(self) -> None:
        self.db.add_column(
            "ip_prefix",
            "pools",
            models.JSONField(
                null=True,
                blank=True,
                default=lambda: "[]",
            ),
        )
        self.db.add_column(
            "ip_prefix",
            "default_address_profile",
            DocumentReferenceField("ip.AddressProfile", null=True, blank=True),
        )
        self.db.add_column(
            "ip_address",
            "allocated_user",
            models.CharField(
                max_length=256,
                null=True,
                blank=True,
            ),
        )
