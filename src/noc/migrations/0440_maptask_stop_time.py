# ----------------------------------------------------------------------
# maptask stop_time
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the stop_time field to map tasks.

    Add the stop_time field to map tasks, clearing existing task data.
    """

    aliases = ["sa.0098_maptask_stop_time"]

    def migrate(self) -> None:
        self.db.execute("DELETE FROM sa_maptask")
        self.db.execute("DELETE FROM sa_reducetask")
        self.db.add_column("sa_maptask", "stop_time", models.DateTimeField())
