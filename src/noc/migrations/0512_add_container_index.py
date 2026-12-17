# ----------------------------------------------------------------------
# add container index
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the container index to managed objects.

    Add an index on the container column of the managed object table.
    """

    aliases = ["sa.0170_add_container_index"]

    def migrate(self) -> None:
        self.db.create_index("sa_managedobject", ["container"], unique=False)
