# ---------------------------------------------------------------------
# Add CommandSnippet.ignore_cli_errors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ignore_cli_errors flag to snippets.

    Add the ignore_cli_errors flag to command snippets.
    """

    aliases = ["sa.0045_snippet_ignore_errors"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_commandsnippet",
            "ignore_cli_errors",
            models.BooleanField(default=False),
        )
