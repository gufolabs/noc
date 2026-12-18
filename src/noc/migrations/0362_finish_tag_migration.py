# ----------------------------------------------------------------------
# finish tag migration
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace legacy sa tags columns with arrays.

    Replace the legacy sa tags columns with the new tag arrays and add GIN
    indexes on them.
    """

    aliases = ["sa.0063_finish_tag_migration"]
    TAG_MODELS = ["sa_activator", "sa_managedobject", "sa_commandsnippet"]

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
