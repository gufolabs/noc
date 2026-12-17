# ----------------------------------------------------------------------
# Reset glyph collection
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["main.0081_reset_glyphs"]

    def migrate(self) -> None:
        self.mongo_db["glyph"].drop()
