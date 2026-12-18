# ---------------------------------------------------------------------
# Add EventClass.is_builtin and EventClassificationRule.is_builtin
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the is_builtin flag to event classes and rules.

    Add the is_builtin flag to the fm_eventclass and fm_eventclassificationrule
    tables.
    """

    aliases = ["fm.0011_is_builtin"]

    def migrate(self) -> None:
        self.db.add_column("fm_eventclass", "is_builtin", models.BooleanField(default=False))
        self.db.add_column(
            "fm_eventclassificationrule",
            "is_builtin",
            models.BooleanField(default=False),
        )
