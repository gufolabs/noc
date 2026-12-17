# ----------------------------------------------------------------------
# initial
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the plpgsql language.

    Create the plpgsql language in PostgreSQL if it is not present.
    """

    aliases = ["main.0001_initial"]

    def migrate(self) -> None:
        # Create plpgsql language when necessary
        if self.db.execute("SELECT COUNT(*) FROM pg_language WHERE lanname='plpgsql'")[0][0] == 0:
            self.db.execute("CREATE LANGUAGE plpgsql")
