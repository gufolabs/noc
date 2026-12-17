# ----------------------------------------------------------------------
# profile preview theme
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the preview theme to user profiles.

    Add the preview theme setting to user profiles.
    """

    aliases = ["main.0051_profile_preview_theme"]

    def migrate(self) -> None:
        self.db.add_column(
            "main_userprofile",
            "preview_theme",
            models.CharField(max_length=32, null=True, blank=True),
        )
