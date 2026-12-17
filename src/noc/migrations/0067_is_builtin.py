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
    aliases = ["fm.0011_is_builtin"]

    def migrate(self) -> None:
        self.db.add_column("fm_eventclass", "is_builtin", models.BooleanField(default=False))
        self.db.add_column(
            "fm_eventclassificationrule",
            "is_builtin",
            models.BooleanField(default=False),
        )
