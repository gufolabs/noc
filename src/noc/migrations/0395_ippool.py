# ----------------------------------------------------------------------
# ippool
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the IPv4 address pool table.

    Create the IPv4 address pool table linking termination groups and VRFs.
    """

    aliases = ["ip.0028_ippool"]

    def migrate(self) -> None:
        AFI_CHOICES = [("4", "IPv4"), ("6", "IPv6")]
        VRF = self.db.mock_model(model_name="VRF", db_table="ip_vrf")
        TerminationGroup = self.db.mock_model(
            model_name="TerminationGroup", db_table="sa_terminationgroup"
        )
        # Adding model "IPv4AddressRange"
        self.db.create_table(
            "ip_ippool",
            (
                ("id", models.AutoField(primary_key=True)),
                (
                    "termination_group",
                    models.ForeignKey(TerminationGroup, on_delete=models.CASCADE),
                ),
                ("vrf", models.ForeignKey(VRF, on_delete=models.CASCADE)),
                ("afi", models.CharField(max_length=1, choices=AFI_CHOICES)),
                (
                    "type",
                    models.CharField(max_length=1, choices=[("D", "Dynamic"), ("S", "Static")]),
                ),
                ("from_address", models.GenericIPAddressField(protocol="IPv4")),
                ("to_address", models.GenericIPAddressField(protocol="IPv4")),
            ),
        )
