# ----------------------------------------------------------------------
# ManagedObjectProfile drop param data discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    def migrate(self) -> None:
        self.db.delete_column("sa_managedobjectprofile", "enable_box_discovery_param_data")
        self.db.delete_column(
            "sa_managedobjectprofile", "box_discovery_param_data_conflict_resolve_policy"
        )
