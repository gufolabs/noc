# ----------------------------------------------------------------------
# Add Resource Group to vc domainprovisioning
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add resource groups to VC provisioning.

    Add the resource group column to VC domain provisioning configurations.
    """

    aliases = ["vc.0026_vcdomainprovisioning_resource_group"]

    def migrate(self) -> None:
        self.db.add_column(
            "vc_vcdomainprovisioningconfig",
            "resource_group",
            models.CharField(max_length=64, null=True, blank=True),
        )
