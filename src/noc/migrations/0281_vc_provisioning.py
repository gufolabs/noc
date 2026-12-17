# ----------------------------------------------------------------------
# vc provisioning
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the VC provisioning config table.

    Create the VCDomainProvisioningConfig table for provisioning virtual
    circuits and enable the provisioning flag on VC domains.
    """

    aliases = ["vc.0006_vc_provisioning"]

    def migrate(self) -> None:
        VCDomain = self.db.mock_model(model_name="VCDomain", db_table="vc_vcdomain")
        ManagedObjectSelector = self.db.mock_model(
            model_name="ManagedObjectSelector", db_table="sa_managedobjectselector"
        )

        # Adding model 'VCDomainProvisioningConfig'
        self.db.create_table(
            "vc_vcdomainprovisioningconfig",
            (
                ("id", models.AutoField(primary_key=True)),
                (
                    "vc_domain",
                    models.ForeignKey(VCDomain, on_delete=models.CASCADE),
                ),
                (
                    "selector",
                    models.ForeignKey(
                        ManagedObjectSelector,
                        on_delete=models.CASCADE,
                    ),
                ),
                ("key", models.CharField(max_length=64)),
                ("value", models.CharField(max_length=256)),
            ),
        )

        # Creating unique_together for [vc_domain, selector, key] on VCDomainProvisioningConfig.
        self.db.create_index(
            "vc_vcdomainprovisioningconfig", ["vc_domain_id", "selector_id", "key"], unique=True
        )

        self.db.add_column(
            "vc_vcdomain",
            "enable_provisioning",
            models.BooleanField(default=False),
        )
