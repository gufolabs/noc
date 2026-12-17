# ----------------------------------------------------------------------
# managedobject location
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the location field to managed objects.

    Add the location field to the sa_managedobject table.
    """

    aliases = ["sa.0011_managedobject_location"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject",
            "location",
            models.CharField(max_length=256, null=True, blank=True),
        )
