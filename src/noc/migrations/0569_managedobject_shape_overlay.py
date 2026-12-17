# ----------------------------------------------------------------------
# ManagedObject, ManagedObjectProfile.shape_overlay_*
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
    """Add the shape overlay settings.

    Add the shape overlay glyph, position and form to managed object profiles
    and managed objects.
    """

    aliases = ["sa.0207_managedobject_shape_overlay"]

    def migrate(self) -> None:
        # ManagedObjectProfile
        self.db.add_column(
            "sa_managedobjectprofile",
            "shape_overlay_glyph",
            DocumentReferenceField("main.Glyph", null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "shape_overlay_position",
            models.CharField(max_length=2, null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "shape_overlay_form",
            models.CharField(max_length=1, null=True, blank=True),
        )
        # ManagedObject
        self.db.add_column(
            "sa_managedobject",
            "shape_overlay_glyph",
            DocumentReferenceField("main.Glyph", null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobject",
            "shape_overlay_position",
            models.CharField(max_length=2, null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobject",
            "shape_overlay_form",
            models.CharField(max_length=1, null=True, blank=True),
        )
