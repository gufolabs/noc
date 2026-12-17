# ---------------------------------------------------------------------
# Add .is_hidden field to CustomField
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the is_hidden flag to custom fields.

    Add the is_hidden flag to the main_customfield table.
    """

    aliases = ["main.0045_customfield_is_hidden"]

    def migrate(self) -> None:
        self.db.add_column("main_customfield", "is_hidden", models.BooleanField(default=False))
