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
    """Convert IP tags to the array format.

    Convert comma-separated tags of IP tables into the new tags array format in
    temporary columns.
    """

    aliases = ["ip.0023_migrate_tags"]
    TAG_MODELS = ["ip_vrfgroup", "ip_vrf", "ip_prefix", "ip_address", "ip_addressrange"]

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
