# ----------------------------------------------------------------------
# Remove Selector field from NetworkSegment
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateMany

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the selector field from segments.

    Remove the legacy selector field from network segment records in MongoDB.
    """

    aliases = ["inv.0022_netsegment_remove_selector"]

    def migrate(self) -> None:
        # NetworkSegment
        ns_coll = self.mongo_db["noc.networksegments"]
        ns_coll.bulk_write(
            [
                UpdateMany(
                    {"selector": {"$exists": True}},
                    {"$unset": {"selector": 1}},
                )
            ]
        )
