# ----------------------------------------------------------------------
# managedobject time_pattern
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the time pattern to managed objects.

    Add a time pattern reference to managed objects.
    """

    aliases = ["sa.0126_managedobject_timepattern"]

    def migrate(self) -> None:
        TimePattern = self.db.mock_model(model_name="TimePattern", db_table="main_timepattern")
        self.db.add_column(
            "sa_managedobject",
            "time_pattern",
            models.ForeignKey(TimePattern, null=True, blank=True, on_delete=models.CASCADE),
        )
