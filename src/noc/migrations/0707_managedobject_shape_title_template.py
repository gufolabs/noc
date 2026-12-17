# ----------------------------------------------------------------------
# ManagedObject, ManagedObjectProfile.shape_title_template
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the shape title template.

    Add the shape title template to managed object profiles and managed
    objects.
    """

    aliases = ["sa.0254_managedobject_shape_title_template"]

    def migrate(self) -> None:
        # ManagedObjectProfile
        self.db.add_column(
            "sa_managedobjectprofile",
            "shape_title_template",
            models.CharField(max_length=256, blank=True, null=True),
        )
        # ManagedObject
        self.db.add_column(
            "sa_managedobject",
            "shape_title_template",
            models.CharField(max_length=256, blank=True, null=True),
        )
