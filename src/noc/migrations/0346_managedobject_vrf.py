# ----------------------------------------------------------------------
# managedobject vrf
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the VRF reference to managed objects.

    Add a VRF reference to managed objects.
    """

    aliases = ["sa.0047_managedobject_vrf"]

    def migrate(self) -> None:
        VRF = self.db.mock_model(model_name="VRF", db_table="ip_vrf")
        self.db.add_column(
            "sa_managedobject",
            "vrf",
            models.ForeignKey(VRF, null=True, blank=True, on_delete=models.CASCADE),
        )
