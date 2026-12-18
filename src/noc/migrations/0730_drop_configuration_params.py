# ----------------------------------------------------------------------
# Drop configuration params, scopes and rules
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the configuration parameters.

    Remove the parameter data discovery columns from managed object profiles
    and drop the configuration parameter, scope and rule collections in
    MongoDB.
    """

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobjectprofile", "enable_box_discovery_param_data")
        self.db.delete_column(
            "sa_managedobjectprofile", "box_discovery_param_data_conflict_resolve_policy"
        )
        mdb = self.mongo_db
        lc = mdb.list_collection_names()
        for collection in (
            "configurationparams",
            "configurationscopes",
            "objectconfigurationrules",
        ):
            if collection in lc:
                mdb.drop_collection(collection)
        if "objects" in lc:
            mdb["objects"].update_many(
                {"cfg_data": {"$exists": True}}, {"$unset": {"cfg_data": ""}}
            )
