# ----------------------------------------------------------------------
# language
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the main_language table.

    Create the main_language table for the Language model.
    """

    aliases = ["main.0004_language"]

    def migrate(self) -> None:
        # Model "Language"
        self.db.create_table(
            "main_language",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=32, unique=True)),
                ("native_name", models.CharField(max_length=32)),
                ("is_active", models.BooleanField(default=False)),
            ),
        )
