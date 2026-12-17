# ----------------------------------------------------------------------
# managedobject description
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0012_managed_object_description"]

    def migrate(self) -> None:
        self.db.rename_column("sa_managedobject", "location", "description")
