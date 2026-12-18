# ----------------------------------------------------------------------
# managedobject coordinates
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the map coordinates to managed objects.

    Add the map coordinates and default zoom to managed objects.
    """

    aliases = ["sa.0127_managedobject_coordinates"]

    def migrate(self) -> None:
        self.db.add_column("sa_managedobject", "x", models.FloatField(null=True, blank=True))
        self.db.add_column("sa_managedobject", "y", models.FloatField(null=True, blank=True))
        self.db.add_column(
            "sa_managedobject", "default_zoom", models.IntegerField(null=True, blank=True)
        )
