# ----------------------------------------------------------------------
# ExtStorage.type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Set the type on external storage documents.

    Set the type field of external storage documents based on their enabled
    functions.
    """

    aliases = ["main.0059_extstorage_type"]

    def migrate(self) -> None:
        db = self.mongo_db
        coll = db["extstorages"]
        coll.update_many({"enable_config_mirror": True}, {"$set": {"type": "config_mirror"}})
        coll.update_many({"enable_beef": True}, {"$set": {"type": "beef"}})
