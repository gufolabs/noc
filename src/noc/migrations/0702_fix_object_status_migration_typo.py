# ----------------------------------------------------------------------
# Cleanup bad object_status documents
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Fix the misspelled status field.

    Fix the misspelled status field in the object status cache collection in
    MongoDB.
    """

    aliases = ["sa.0250_fix_object_status_migration_typo"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.cache.object_status"]
        coll.update_many({"statue": {"$exists": True}}, {"$set": {"status": True}})
        coll.update_many({"statue": {"$exists": True}}, {"$unset": {"statue": 1}})
