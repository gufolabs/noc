# ----------------------------------------------------------------------
# Project.shape_overlay_*
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the shape overlay columns to projects.

    Add the shape_overlay_glyph, shape_overlay_position and shape_overlay_form
    columns to the project_project table.
    """

    aliases = ["project.0002_shape_overlay"]

    def migrate(self) -> None:
        self.db.add_column(
            "project_project",
            "shape_overlay_glyph",
            DocumentReferenceField("main.Glyph", null=True, blank=True),
        )
        self.db.add_column(
            "project_project",
            "shape_overlay_position",
            models.CharField(max_length=2, null=True, blank=True),
        )
        self.db.add_column(
            "project_project",
            "shape_overlay_form",
            models.CharField(max_length=1, null=True, blank=True),
        )
