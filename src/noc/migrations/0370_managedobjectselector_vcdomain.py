# ----------------------------------------------------------------------
# managedobjectselector vc_domain
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add VRF and VC domain filters to selectors.

    Add VRF and VC domain filter references to managed object selectors.
    """

    aliases = ["sa.0071_managedobjectselector_vcdomain"]

    def migrate(self) -> None:
        VRF = self.db.mock_model(model_name="VRF", db_table="ip_vrf")
        VCDomain = self.db.mock_model(model_name="VCDomain", db_table="vc_vcdomain")
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_vrf",
            models.ForeignKey(VRF, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_vc_domain",
            models.ForeignKey(
                VCDomain,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
