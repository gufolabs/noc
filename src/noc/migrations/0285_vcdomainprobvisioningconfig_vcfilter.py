# ----------------------------------------------------------------------
# vcdomainprovisioningconfig filter
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add VC filters to provisioning configs.

    Add a VC filter reference to VC domain provisioning configs.
    """

    aliases = ["vc.0010_vcdomainprobvisioningconfig_vcfilter"]

    def migrate(self) -> None:
        VCFilter = self.db.mock_model(model_name="VCFilter", db_table="vc_vcfilter")
        self.db.add_column(
            "vc_vcdomainprovisioningconfig",
            "vc_filter",
            models.ForeignKey(VCFilter, null=True, blank=True, on_delete=models.CASCADE),
        )
