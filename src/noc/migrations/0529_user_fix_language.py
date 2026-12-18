# ----------------------------------------------------------------------
# Fix User.preferred_language defaults
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Fix the user preferred language values.

    Fix the en-us preferred language values and the column default to en.
    """

    aliases = ["aaa.0006_user_fix_language"]

    def migrate(self) -> None:
        # Set proper preferred language
        self.db.execute(
            """
            UPDATE auth_user
            SET preferred_language = %s
            WHERE preferred_language = %s
            """,
            ["en", "en-us"],
        )
        current_default = self.db.execute(
            """
            SELECT column_default
            FROM information_schema.columns
            WHERE
              table_name = 'auth_user'
              AND column_name='preferred_language'
            """
        )[0][0]
        # May return
        # 'en-us'::character varying
        if "en-us" in current_default:
            self.db.execute(
                """
                ALTER TABLE auth_user
                ALTER COLUMN preferred_language SET DEFAULT 'en'
                """
            )
