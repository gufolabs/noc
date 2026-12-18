# ----------------------------------------------------------------------
# Migrate is_regex to is_matching field
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Flag the regex labels as matching.

    Flag the regex labels in MongoDB as matching labels.
    """

    aliases = ["main.0064_migrate_is_matching_labels"]

    def migrate(self) -> None:
        self.mongo_db["labels"].update_many({"is_regex": True}, {"$set": {"is_matching": True}})
