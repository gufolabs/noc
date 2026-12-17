# ----------------------------------------------------------------------
# Cleanup changelog collection
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Empty the metrics log collection.

    Empty the metrics log collection in MongoDB.
    """

    aliases = ["pm.0014_cleanup_changelog"]

    def migrate(self) -> None:
        self.mongo_db["metricslog"].delete_many({})
