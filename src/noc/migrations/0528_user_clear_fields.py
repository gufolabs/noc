# ----------------------------------------------------------------------
# Remove unused legacy fields from User model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy is_staff column.

    Applied to the user table if the column is present.
    """

    aliases = ["aaa.0005_user_clear_fields"]

    def migrate(self) -> None:
        if self.db.has_column("auth_user", "is_staff"):
            self.db.delete_column("auth_user", "is_staff")
