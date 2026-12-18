# ----------------------------------------------------------------------
# Rename crontab collection to crontabs
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename the crontab collection to crontabs.

    The CronTab model uses the explicit crontabs collection name.
    Moves the data from the legacy derived cron_tab collection.
    """

    def migrate(self) -> None:
        db = self.mongo_db
        if db["cron_tab"].find_one({}) is not None and db["crontabs"].find_one({}) is None:
            db["cron_tab"].rename("crontabs")
