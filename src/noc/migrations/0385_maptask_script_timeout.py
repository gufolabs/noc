# ----------------------------------------------------------------------
# maptask script_timeout
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the script_timeout field to map tasks.

    Add the script_timeout field to map tasks.
    """

    aliases = ["sa.0086_maptask_script_timeout"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_maptask",
            "script_timeout",
            models.IntegerField(null=True, blank=True),
        )
