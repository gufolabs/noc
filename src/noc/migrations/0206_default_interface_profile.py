# ---------------------------------------------------------------------
# Create "default" interface profie
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration

DEFAULT_NAME = "default"


class Migration(BaseMigration):
    """Create the default interface profile.

    Create the default interface profile in MongoDB if it does not exist.
    """

    aliases = ["inv.0003_default_interface_profile"]

    def migrate(self) -> None:
        c = self.mongo_db.noc.interface_profiles
        if not c.count_documents({"name": DEFAULT_NAME}):
            c.insert_one(
                {
                    "name": DEFAULT_NAME,
                    "description": "Fallback interface profile.\nDo not remove or rename",
                    "link_events": "A",
                }
            )
