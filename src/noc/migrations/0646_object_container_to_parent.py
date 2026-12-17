# ----------------------------------------------------------------------
# Rename Object.container to parent
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the object container field to parent.

    Rename the container field of object records in MongoDB to parent.
    """

    aliases = ["inv.0039_object_container_to_parent"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.objects"]
        coll.update_many({"container": {"$exists": True}}, {"$rename": {"container": "parent"}})
