# ----------------------------------------------------------------------
# Reset .shape_overlay_glyph
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Reset the shape overlay glyphs.

    Reset the shape overlay glyph of managed object profiles and managed
    objects.
    """

    aliases = ["sa.0269_reset_glyphs"]

    def migrate(self) -> None:
        self.db.execute("UPDATE sa_managedobjectprofile SET shape_overlay_glyph = NULL")
        self.db.execute("UPDATE sa_managedobject SET shape_overlay_glyph = NULL")
