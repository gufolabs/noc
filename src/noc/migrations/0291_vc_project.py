# ---------------------------------------------------------------------
# VC.project field
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the project field to virtual circuits.

    Add the project field to virtual circuits.
    """

    aliases = ["vc.0016_vc_project"]

    def migrate(self) -> None:
        self.db.add_column(
            "vc_vc",
            "project",
            models.CharField(max_length=256, null=True, blank=True, db_index=True),
        )
