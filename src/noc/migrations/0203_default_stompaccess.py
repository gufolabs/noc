# ---------------------------------------------------------------------
# Default stomp users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["main.0047_default_stompaccess"]

    def migrate(self) -> None:
        s = self.mongo_db.noc.stomp_access
        if not s.count_documents({}):
            s.insert_one({"user": "noc", "password": "noc", "is_active": True})
