# ----------------------------------------------------------------------
# vc style
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add styles to VC domains and virtual circuits.

    Add a style reference to VC domains and virtual circuits.
    """

    aliases = ["vc.0015_vc_style"]

    def migrate(self) -> None:
        Style = self.db.mock_model(model_name="Style", db_table="main_style")
        self.db.add_column(
            "vc_vcdomain",
            "style",
            models.ForeignKey(Style, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.add_column(
            "vc_vc",
            "style",
            models.ForeignKey(Style, null=True, blank=True, on_delete=models.CASCADE),
        )
