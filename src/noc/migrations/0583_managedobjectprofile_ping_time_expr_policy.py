# ----------------------------------------------------------------------
# ManagedObjectProfile ping time expr policy
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ping time expression policy.

    Add the ping time expression policy to managed object profiles.
    """

    aliases = ["sa.0221_managedobjectprofile_ping_time_expr_policy"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "ping_time_expr_policy",
            models.CharField(
                choices=[("D", "Disable ping"), ("E", "Enable ping but dont follow status")],
                max_length=1,
                default="D",
            ),
        )
