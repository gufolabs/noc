# ----------------------------------------------------------------------
# no category
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the KB category table.

    Drop the KB category table and its many-to-many links to entries and
    templates.
    """

    aliases = ["kb.0007_no_category"]

    def migrate(self) -> None:
        self.db.delete_table("kb_kbentrytemplate_categories")
        self.db.delete_table("kb_kbentry_categories")
        self.db.delete_table("kb_kbcategory")
