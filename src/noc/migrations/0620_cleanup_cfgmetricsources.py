# ----------------------------------------------------------------------
# Cleanup cfgmetricsources collection
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Empty the config metric sources collection.

    Empty the configuration metric sources collection in MongoDB.
    """

    aliases = ["pm.0013_cleanup_cfgmetricsources"]

    def migrate(self) -> None:
        self.mongo_db["ds_cfgmetricsources"].delete_many({})
