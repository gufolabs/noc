# ----------------------------------------------------------------------
# mimetype
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the main_mimetype table.

    Create the main_mimetype table mapping file extensions to MIME types.
    """

    aliases = ["main.0007_mimetype"]

    def migrate(self) -> None:
        # Model 'MIMEType'
        self.db.create_table(
            "main_mimetype",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("extension", models.CharField(max_length=32, unique=True)),
                ("mime_type", models.CharField(max_length=63)),
            ),
        )
