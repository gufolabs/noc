# ---------------------------------------------------------------------
# PyRule.handler
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the handler field to PyRules.

    Add the handler field to PyRules, drop the is_builtin flag and make the
    text field nullable.
    """

    aliases = ["main.0053_pyrule_handler"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_pyrule",
            "handler",
            models.CharField(max_length=255, null=True, blank=True),
        )
        self.db.delete_column("main_pyrule", "is_builtin")
        self.db.execute('ALTER TABLE main_pyrule ALTER "text" DROP NOT NULL')
