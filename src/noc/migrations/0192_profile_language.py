# ----------------------------------------------------------------------
# profile language
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the profile language reference with a code field.

    Replace the user profile language reference with a plain language code
    field.
    """

    aliases = ["main.0036_profile_language"]

    def migrate(self) -> None:
        self.db.delete_column("main_userprofile", "preferred_language_id")
        self.db.add_column(
            "main_userprofile",
            "preferred_language",
            models.CharField(max_length=16, null=True, blank=True),
        )
