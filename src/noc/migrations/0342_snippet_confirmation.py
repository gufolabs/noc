# ----------------------------------------------------------------------
# snippet confirmation
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the confirmation flag to command snippets.

    Add the require_confirmation flag to command snippets.
    """

    aliases = ["sa.0043_snippet_confirmation"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_commandsnippet",
            "require_confirmation",
            models.BooleanField(default=False),
        )
