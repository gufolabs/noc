# ----------------------------------------------------------------------
# managedobjectprofile config_discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Rename config polling to config discovery.

    Rename the config polling columns of managed object profiles to config
    discovery.
    """

    aliases = ["sa.0091_managedobjectprofile_configdiscovery"]

    def migrate(self) -> None:
        self.db.execute(
            "ALTER TABLE sa_managedobjectprofile RENAME enable_config_polling TO enable_config_discovery"
        )
        self.db.execute(
            "ALTER TABLE sa_managedobjectprofile RENAME config_polling_min_interval TO config_discovery_min_interval"
        )
        self.db.execute(
            "ALTER TABLE sa_managedobjectprofile RENAME config_polling_max_interval TO config_discovery_max_interval"
        )
