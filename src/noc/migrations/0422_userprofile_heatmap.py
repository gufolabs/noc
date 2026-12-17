# ----------------------------------------------------------------------
# userprofile heatmap
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add heatmap settings to user profiles.

    Add heatmap location and zoom settings to user profiles.
    """

    aliases = ["main.0056_userprofile_heatmap"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_userprofile", "heatmap_lon", models.FloatField(blank=True, null=True)
        )
        self.db.add_column(
            "main_userprofile", "heatmap_lat", models.FloatField(blank=True, null=True)
        )
        self.db.add_column(
            "main_userprofile", "heatmap_zoom", models.IntegerField(blank=True, null=True)
        )
