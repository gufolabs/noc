# ----------------------------------------------------------------------
# ManagedObjectProfile cable abduction settings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the cable abduction settings.

    Add the cable abduction detection window and threshold to managed object
    profiles.
    """

    aliases = ["sa.0212_managedobjectprofile_cable_abduction"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "abduct_detection_window",
            models.IntegerField(default=0),
        )
        self.db.add_column(
            "sa_managedobjectprofile", "abduct_detection_threshold", models.IntegerField(default=0)
        )
