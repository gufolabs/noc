# ---------------------------------------------------------------------
# pyrule is_builtin
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the is_builtin flag to PyRules.

    Add the is_builtin flag to the main_pyrule table.
    """

    aliases = ["main.0022_pyrule_is_builtin"]

    def migrate(self) -> None:
        self.db.add_column("main_pyrule", "is_builtin", models.BooleanField(default=False))
