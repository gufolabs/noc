# ----------------------------------------------------------------------
# ManagedObjectProfile config fetch settings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the config fetch policy.

    Add the config fetch startup or running policy to managed object profiles
    and managed objects.
    """

    aliases = ["sa.0196_managedobjectprofile_config_fetch"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "config_fetch_policy",
            models.CharField(
                max_length=1,
                choices=[("s", "Startup"), ("r", "Running")],
                default="r",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "config_fetch_policy",
            models.CharField(
                max_length=1,
                choices=[("P", "From Profile"), ("s", "Startup"), ("r", "Running")],
                default="P",
            ),
        )
