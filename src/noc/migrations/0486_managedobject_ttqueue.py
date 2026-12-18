# ----------------------------------------------------------------------
# managedobject tt_queue
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ticket queue field to managed objects.

    Add the trouble ticket queue field to managed objects.
    """

    aliases = ["sa.0144_managedobject_ttqueue"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "tt_queue", models.CharField(max_length=64, null=True, blank=True)
        )
