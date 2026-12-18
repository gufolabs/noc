# ----------------------------------------------------------------------
# finish migrate tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the legacy VC tags column with an array.

    Replace the legacy VC tags column with the new tag array and add a GIN
    index on it.
    """

    aliases = ["vc.0022_finish_tag_migration"]
    TAG_MODELS = ["vc_vc"]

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
