# ----------------------------------------------------------------------
# Migrate is_regex to is_matching field
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["main.0064_migrate_is_matching_labels"]

    def migrate(self) -> None:
        self.mongo_db["labels"].update_many({"is_regex": True}, {"$set": {"is_matching": True}})
