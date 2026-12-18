# ----------------------------------------------------------------------
# default activator
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the default local activator.

    The activator listens on 127.0.0.1 and is created only if no activator
    exists yet.
    """

    aliases = ["sa.0006_default_activator"]

    def migrate(self) -> None:
        if self.db.execute("SELECT COUNT(*) FROM sa_activator")[0][0] == 0:
            self.db.execute(
                "INSERT INTO sa_activator(name,ip,is_active,auth) VALUES('default','127.0.0.1',true,'xxxxxxxxxxx')"
            )
