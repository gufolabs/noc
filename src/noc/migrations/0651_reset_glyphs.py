# ----------------------------------------------------------------------
# Reset ObjectModel.glyph
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the object model glyph field.

    Remove the glyph field from object model records in MongoDB.
    """

    aliases = ["inv.0044_reset_glyphs"]

    def migrate(self) -> None:
        coll = self.mongo_db["inv.objectmodels"]
        coll.update_many({"glyph": {"$exists": True}}, {"$unset": {"glyph": ""}})
