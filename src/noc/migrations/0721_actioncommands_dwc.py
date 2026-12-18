# ----------------------------------------------------------------------
# Migrate ActionCommand.disable_when_change
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the legacy disable_when_change values.

    Remove legacy boolean disable when change values from action commands in
    MongoDB.
    """

    aliases = ["sa.0268_actioncommands_dwc"]

    def migrate(self) -> None:
        coll = self.mongo_db["noc.actioncommands"]
        coll.update_many(
            {"disable_when_change": {"$in": [True, False]}}, {"$unset": {"disable_when_change": ""}}
        )
