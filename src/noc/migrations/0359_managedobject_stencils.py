# ----------------------------------------------------------------------
# managedobjectprofile stencils
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the shape field to profiles and objects.

    Add the shape field to managed object profiles and managed objects.
    """

    aliases = ["sa.0060_managedobject_stencils"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "shape",
            models.CharField(blank=True, null=True, max_length=128),
        )
        self.db.add_column(
            "sa_managedobject",
            "shape",
            models.CharField(blank=True, null=True, max_length=128),
        )
