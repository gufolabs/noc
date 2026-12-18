# ----------------------------------------------------------------------
# snippet permissions
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add permission fields to command snippets.

    Add the permission name and display_in_menu fields to command snippets.
    """

    aliases = ["sa.0044_snippet_permissions"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_commandsnippet",
            "permission_name",
            models.CharField(max_length=64, null=True, blank=True),
        )
        self.db.add_column(
            "sa_commandsnippet",
            "display_in_menu",
            models.BooleanField(default=False),
        )
