# ---------------------------------------------------------------------
# object max scripts
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the max_scripts limit to managed objects.

    Add the max_scripts limit to managed objects.
    """

    aliases = ["sa.0042_object_max_scripts"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject",
            "max_scripts",
            models.IntegerField(null=True, blank=True),
        )
