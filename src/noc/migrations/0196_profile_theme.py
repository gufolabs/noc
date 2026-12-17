# ----------------------------------------------------------------------
# profile theme
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["main.0040_profile_theme"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_userprofile",
            "theme",
            models.CharField(max_length=32, null=True, blank=True),
        )
