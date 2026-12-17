# ----------------------------------------------------------------------
# Migrate ObjectData
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Copy object data to the managed object fields.

    Copy object data from the MongoDB object data collection into the new
    managed object fields.
    """

    aliases = ["sa.0226_managedobject_objectdata_migrate"]

    def migrate(self) -> None:
        # Create uplinks fields
        coll = self.mongo_db["noc.objectdata"]
        for data in coll.find({}):
            self.db.execute(
                """
                UPDATE sa_managedobject
                SET uplinks = %s, rca_neighbors = %s, dlm_windows = %s,
                adm_path = %s, segment_path = %s, container_path = %s
                WHERE id = %s
                """,
                [
                    data.get("uplinks", []),
                    data.get("rca_neighbors", []),
                    data.get("dlm_windows", []),
                    data.get("adm_path", []),
                    [str(x) for x in data.get("segment_path", [])],
                    [str(x) for x in data.get("container_path", [])],
                    data["_id"],
                ],
            )
