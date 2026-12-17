# ----------------------------------------------------------------------
# Set workflow
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import bson

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Assign the Default workflow to profiles and objects.

    Assign the Default workflow and its Ready state to all supplier and
    subscriber profiles and objects.
    """

    aliases = ["crm.0001_workflow"]

    def migrate(self) -> None:
        db = self.mongo_db
        wf = bson.ObjectId("5a1d078e1bb627000151a17d")
        state = bson.ObjectId("5a1d07b41bb627000151a18b")
        db["noc.supplierprofiles"].update_many({}, {"$set": {"workflow": wf}})
        db["noc.subscriberprofiles"].update_many({}, {"$set": {"workflow": wf}})
        db["noc.subscribers"].update_many({}, {"$set": {"state": state}})
        db["noc.suppliers"].update_many({}, {"$set": {"state": state}})
