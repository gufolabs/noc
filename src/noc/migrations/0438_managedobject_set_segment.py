# ----------------------------------------------------------------------
# managedobject set segment
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign the first segment to managed objects.

    Assign the first network segment to all existing managed objects.
    """

    aliases = ["sa.0096_managedobject_set_segment"]

    def migrate(self) -> None:
        # Get first segment
        ns = self.mongo_db["noc.networksegments"].find_one({}, sort=[("name", 1)])
        assert ns is not None
        self.db.execute(
            """
            UPDATE sa_managedobject
            SET segment=%s
            """,
            [str(ns["_id"])],
        )
