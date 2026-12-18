# ----------------------------------------------------------------------
# drop repo path
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the legacy repository path from managed objects.

    Remove the legacy repository path and configuration management flag columns
    from managed objects.
    """

    aliases = ["sa.0077_drop_repo_path"]

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobject", "is_configuration_managed")
        self.db.delete_column("sa_managedobject", "repo_path")
