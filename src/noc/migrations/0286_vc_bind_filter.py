# ----------------------------------------------------------------------
# vc bind filter
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import CIDRField


class Migration(BaseMigration):
    """Create the VCBindFilter table.

    Create the VCBindFilter table and add the enable_vc_bind_filter flag to VC
    domains.
    """

    aliases = ["vc.0011_vc_bind_filter"]

    def migrate(self) -> None:
        # Adding model 'VCBindFilter'
        VCDomain = self.db.mock_model(model_name="VCDomain", db_table="vc_vcdomain")
        VRF = self.db.mock_model(model_name="VRF", db_table="ip_vrf")
        VCFilter = self.db.mock_model(model_name="VCFilter", db_table="vc_vcfilter")
        self.db.create_table(
            "vc_vcbindfilter",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "vc_domain",
                    models.ForeignKey(VCDomain, on_delete=models.CASCADE),
                ),
                ("vrf", models.ForeignKey(VRF, on_delete=models.CASCADE)),
                ("prefix", CIDRField()),
                (
                    "vc_filter",
                    models.ForeignKey(VCFilter, on_delete=models.CASCADE),
                ),
            ),
        )

        # Adding field 'VCDomain.enable_vc_bind_filter'
        self.db.add_column(
            "vc_vcdomain",
            "enable_vc_bind_filter",
            models.BooleanField(default=False),
        )
