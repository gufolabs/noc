# ---------------------------------------------------------------------
# reducetask script
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the reduce script of reduce tasks.

    Replace the reduce_script column of reduce tasks with the generic script
    column, clearing existing task data.
    """

    aliases = ["sa.0027_reducetask_script"]

    def migrate(self) -> None:
        self.db.execute("DELETE FROM sa_maptask")
        self.db.execute("DELETE FROM sa_reducetask")
        self.db.execute("COMMIT")
        self.db.add_column("sa_reducetask", "script", models.TextField())
        self.db.delete_column("sa_reducetask", "reduce_script")
