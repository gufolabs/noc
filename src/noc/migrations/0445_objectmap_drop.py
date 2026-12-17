# ----------------------------------------------------------------------
# object_map drop
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC models
# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0103_objectmap_drop"]

    def migrate(self) -> None:
        self.mongo_db.noc.cache.object_map.drop()
