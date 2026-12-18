# ----------------------------------------------------------------------
# Remove Pxxxx from sa_managedobject if quantity is zero.
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove empty auto-generated pool records.

    Remove empty auto-generated P0000 style pool records from MongoDB that have
    no managed objects.
    """

    aliases = ["main.0071_del_PXXXX_is_null"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.pools"]
        pattern = re.compile(r"^P\d{4}$")

        for pool in coll.find({}):
            rows_obj = self.db.execute(
                "select name from sa_managedobject where pool = %s", [str(pool["_id"])]
            )
            if not rows_obj and pattern.match(pool["name"]):
                coll.delete_one({"_id": pool["_id"]})
