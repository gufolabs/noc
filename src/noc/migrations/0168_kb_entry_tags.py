# ----------------------------------------------------------------------
# Change KBEntryTags field type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert KB entry tags to a text array.

    Convert the KB entry tags field from a comma-separated string to a text
    array.
    """

    aliases = ["kb.0008_kb_entry_tags"]

    def migrate(self) -> None:
        self.db.execute(
            "ALTER TABLE kb_kbentry ALTER COLUMN tags TYPE text[] USING regexp_split_to_array(tags, ',')"
        )
