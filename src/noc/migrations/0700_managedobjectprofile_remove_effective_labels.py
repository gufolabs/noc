# ----------------------------------------------------------------------
# Remove effective_labels on ManagedObjectProfile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the profile effective labels column.

    Remove the effective labels column from the managed object profile table.
    """

    aliases = ["sa.0248_managedobjectprofile_remove_effective_labels"]

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobjectprofile", "effective_labels")
