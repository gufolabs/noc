# ----------------------------------------------------------------------
# address mac
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import MACField


class Migration(BaseMigration):
    """Add MAC and managed object fields to IPv4 addresses.

    Add the MAC address, managed object and auto_update_mac fields to IPv4
    addresses.
    """

    aliases = ["ip.0012_address_mac"]

    def migrate(self) -> None:
        ManagedObject = self.db.mock_model(model_name="ManagedObject", db_table="sa_managedobject")
        self.db.add_column("ip_ipv4address", "mac", MACField(null=True, blank=True))
        self.db.add_column(
            "ip_ipv4address",
            "managed_object",
            models.ForeignKey(ManagedObject, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.add_column(
            "ip_ipv4address",
            "auto_update_mac",
            models.BooleanField(default=False),
        )
