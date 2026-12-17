# ----------------------------------------------------------------------
# alter user access
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the user access selector mandatory.

    Make the selector reference of user access rows mandatory.
    """

    aliases = ["sa.0024_alter_useraccess"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_useraccess ALTER selector_id SET NOT NULL")
