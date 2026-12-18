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
    """Convert peer tags to the array format.

    Convert comma-separated peer tags into the new tags array format in
    temporary columns.
    """

    aliases = ["peer.0036_migrate_tags"]
    TAG_MODELS = ["peer_as", "peer_asset", "peer_peer"]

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
