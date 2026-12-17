# ----------------------------------------------------------------------
# Remove User.preferred_language
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the preferred_language column.

    Remove the preferred_language column from user accounts.
    """

    aliases = ["aaa.0012_remove_user_preferred_language"]

    def migrate(self) -> None:
        self.db.delete_column("auth_user", "preferred_language")
