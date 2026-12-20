# ---------------------------------------------------------------------
# Create *default* pool
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the default pools.

    Create the default pool and per-activator pools in MongoDB.
    """

    aliases = ["main.0055_default_pool"]

    def migrate(self) -> None:
        mdb = self.mongo_db
        mdb["noc.pools"].insert_one({"name": "default", "description": "default"})
        for a_id, name in self.db.execute("SELECT id, name FROM sa_activator"):
            mdb["noc.pools"].insert_one({"name": f"P{int(a_id):04}", "description": name})

    def backwards(self) -> None:
        pass
