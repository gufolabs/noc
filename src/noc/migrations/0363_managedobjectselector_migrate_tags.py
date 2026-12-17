# ----------------------------------------------------------------------
# managedobjectselector migrate tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import TagsField


class Migration(BaseMigration):
    """Convert selector filter tags to arrays.

    Convert the comma-separated filter tags of managed object selectors into
    the new tags array format.
    """

    aliases = ["sa.0064_managedobjectselector_migrate_tags"]

    def migrate(self) -> None:
        # Create temporary tags fields
        self.db.add_column(
            "sa_managedobjectselector", "tmp_filter_tags", TagsField(null=True, blank=True)
        )
        # Migrate data
        self.db.execute(
            """
            UPDATE sa_managedobjectselector
            SET tmp_filter_tags = string_to_array(regexp_replace(filter_tags, ',$', ''), ',')
            WHERE filter_tags != ''
            """
        )
