# ----------------------------------------------------------------------
# Restore User.last_login
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db.models import DateTimeField

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Recreate the last_login column.

    Recreate the last_login column of the user table if it is missing.
    """

    aliases = ["aaa.0007_user_last_login"]

    def migrate(self) -> None:
        if not self.db.has_column("auth_user", "last_login"):
            self.db.add_column("auth_user", "last_login", DateTimeField(blank=True, null=True))
