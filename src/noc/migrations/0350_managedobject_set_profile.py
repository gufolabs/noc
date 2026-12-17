# ----------------------------------------------------------------------
# managedobject set profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign the default profile to managed objects.

    Assign the default managed object profile to all existing managed objects.
    """

    aliases = ["sa.0051_managedobject_set_profile"]

    def migrate(self) -> None:
        r = self.db.execute("SELECT id FROM sa_managedobjectprofile WHERE name='default'")
        p_id = r[0][0]
        self.db.execute("UPDATE sa_managedobject SET object_profile_id = %s", [p_id])
