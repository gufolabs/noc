# ----------------------------------------------------------------------
# managedobject vc_domain
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the VC domain reference to managed objects.

    Add a VC domain reference to managed objects.
    """

    aliases = ["sa.0069_managedobject_vcdomain"]

    def migrate(self) -> None:
        VCDomain = self.db.mock_model(model_name="VCDomain", db_table="vc_vcdomain")
        self.db.add_column(
            "sa_managedobject",
            "vc_domain",
            models.ForeignKey(VCDomain, null=True, blank=True, on_delete=models.CASCADE),
        )
