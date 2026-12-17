# ----------------------------------------------------------------------
# migrate tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import TagsField


class Migration(BaseMigration):
    """Convert VC tags to the array format.

    Convert comma-separated VC tags into the new tags array format in a
    temporary column.
    """

    aliases = ["vc.0021_migrate_tags"]
    TAG_MODELS = ["vc_vc"]

    def migrate(self) -> None:
        # Create temporary tags fields
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tmp_tags", TagsField(null=True, blank=True))
        # Migrate data
        for m in self.TAG_MODELS:
            self.db.execute(
                f"""
            UPDATE {m}
            SET tmp_tags = string_to_array(regexp_replace(tags, ',$', ''), ',')
            WHERE tags != ''
            """
            )
