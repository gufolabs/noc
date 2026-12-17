# ----------------------------------------------------------------------
# default managedobjectprofile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the default managed object profile.

    Create the default managed object profile.
    """

    aliases = ["sa.0049_default_managedobjectprofile"]

    def migrate(self) -> None:
        self.db.execute(
            """
        INSERT INTO sa_managedobjectprofile(name)
        VALUES('default')
        """
        )
