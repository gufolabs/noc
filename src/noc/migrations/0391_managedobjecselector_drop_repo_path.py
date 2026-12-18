# ----------------------------------------------------------------------
# managedobjectselector drop repo_path
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the repository path filter from selectors.

    Remove the legacy repository path filter from managed object selectors.
    """

    aliases = ["sa.0092_managedobjecselector_drop_repo_path"]

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobjectselector", "filter_repo_path")
