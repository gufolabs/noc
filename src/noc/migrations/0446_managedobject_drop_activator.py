# ----------------------------------------------------------------------
# managedobject drop activator_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the activator reference from managed objects.

    Remove the activator reference from managed objects.
    """

    aliases = ["sa.0104_managedobject_drop_activator"]

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobject", "activator_id")
