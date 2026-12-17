# ----------------------------------------------------------------------
# finish tag migration
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace legacy IP tags columns with arrays.

    Replace the legacy tags columns with the new tag arrays and add GIN indexes
    on them.
    """

    aliases = ["ip.0024_finish_tag_migration"]
    TAG_MODELS = ["ip_vrfgroup", "ip_vrf", "ip_prefix", "ip_address", "ip_addressrange"]

    def migrate(self) -> None:
        # Drop old tags
        for m in self.TAG_MODELS:
            self.db.delete_column(m, "tags")
        # Rename new tags
        for m in self.TAG_MODELS:
            self.db.rename_column(m, "tmp_tags", "tags")
        # Create indexes
        for m in self.TAG_MODELS:
            self.db.execute(f'CREATE INDEX x_{m}_tags ON "{m}" USING GIN("tags")')
