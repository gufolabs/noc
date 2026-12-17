# ----------------------------------------------------------------------
# managedobject path size
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0035_management_object_path_size"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_managedobject ALTER remote_path TYPE VARCHAR(256)")
