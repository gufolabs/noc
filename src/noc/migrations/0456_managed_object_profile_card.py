# ----------------------------------------------------------------------
# managedobjectprofile card
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the card name to profiles.

    Add the card name setting to managed object profiles.
    """

    aliases = ["sa.0114_managed_object_profile_card"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "card",
            models.CharField(max_length=256, blank=True, null=True, default="managedobject"),
        )
