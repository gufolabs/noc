# ----------------------------------------------------------------------
# fix ttl index
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0088_fix_ttl_index"]

    def migrate(self) -> None:
        c = self.mongo_db["noc.log.sa.interaction"]
        c.drop_index("expire_1")
