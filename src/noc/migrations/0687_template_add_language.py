# ----------------------------------------------------------------------
# Template add language
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["main.0080_template_add_language"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_template",
            "language",
            models.CharField(max_length=16, null=True, blank=True),
        )
