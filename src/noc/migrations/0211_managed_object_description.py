# ----------------------------------------------------------------------
# managedobject description
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the location column to description.

    Rename the location column of the sa_managedobject table to description.
    """

    aliases = ["sa.0012_managed_object_description"]

    def migrate(self) -> None:
        self.db.rename_column("sa_managedobject", "location", "description")
