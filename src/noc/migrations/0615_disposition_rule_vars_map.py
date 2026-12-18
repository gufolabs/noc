# ----------------------------------------------------------------------
# Add Vars mapping to Event Disposition Rule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the disposition rule variables field.

    Rename the vars_conditions field of disposition rules in MongoDB to vars_op
    and convert the field names to name keys.
    """

    aliases = ["fm.0064_disposition_rule_vars_map"]

    def migrate(self) -> None:
        coll = self.mongo_db["dispositionrules"]
        coll.update_many(
            {"vars_conditions": {"$exists": True}},
            {"$rename": {"vars_conditions": "vars_op"}},
        )
        bulk = []
        for d in coll.find({"vars_op.field": {"$exists": True}}):
            for v in d["vars_op"]:
                v["name"] = v.pop("field")
            bulk.append(UpdateOne({"_id": d["_id"]}, {"$set": {"vars_op": d["vars_op"]}}))
        if bulk:
            coll.bulk_write(bulk)
        # Send Update datastream
