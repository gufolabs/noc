# ----------------------------------------------------------------------
# eventclassificationre expression
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["fm.0023_eventclassificationre_expression"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_eventclassificationre",
            "is_expression",
            models.BooleanField(default=False),
        )
