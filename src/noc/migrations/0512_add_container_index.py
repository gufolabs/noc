# ----------------------------------------------------------------------
# add container index
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0170_add_container_index"]

    def migrate(self) -> None:
        self.db.create_index("sa_managedobject", ["container"], unique=False)
