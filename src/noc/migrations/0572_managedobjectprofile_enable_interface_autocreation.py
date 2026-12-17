# ----------------------------------------------------------------------
# ManagedObjectProfile.enable_interface_autocreation
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the interface autocreation flag.

    Add the interface autocreation flag to managed object profiles.
    """

    aliases = ["sa.0210_managedobjectprofile_enable_interface_autocreation"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_interface_autocreation",
            models.BooleanField(default=False),
        )
