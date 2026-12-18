# ----------------------------------------------------------------------
# Reset Project.shape_overlay_glyph
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------


# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Reset project shape overlay glyphs.

    Reset the shape_overlay_glyph field of all projects to NULL.
    """

    aliases = ["project.0005_reset_glyphs"]

    def migrate(self) -> None:
        self.db.execute("UPDATE project_project SET shape_overlay_glyph = NULL")
