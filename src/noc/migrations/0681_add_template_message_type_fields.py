# ----------------------------------------------------------------------
# Add message_type to Template models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the message type fields to templates.

    Add the system flag, message type and context data columns to templates and
    make the body optional.
    """

    aliases = ["main.0074_add_template_message_type_fields"]

    def migrate(self) -> None:
        self.db.add_column("main_template", "is_system", models.BooleanField(default=False))
        self.db.add_column("main_template", "message_type", models.TextField(blank=True, null=True))
        self.db.add_column(
            "main_template",
            "context_data",
            models.TextField(blank=True, null=True),
        )
        self.db.execute("ALTER TABLE main_template ALTER COLUMN body DROP NOT NULL")
