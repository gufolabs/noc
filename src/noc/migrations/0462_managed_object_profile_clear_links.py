# ----------------------------------------------------------------------
# managedobjectprofile clear_links
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the link clearing flags to profiles.

    Add the link clearing flags on platform and serial change to managed object
    profiles.
    """

    aliases = ["sa.0120_managed_object_profile_clear_links"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "clear_links_on_platform_change",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "clear_links_on_serial_change",
            models.BooleanField(default=False),
        )
