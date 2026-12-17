# ----------------------------------------------------------------------
# ManagedObjectProfile enable box discovery_param_data
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the parameter data discovery flag.

    Add the parameter data box discovery flag and conflict resolution policy to
    managed object profiles.
    """

    aliases = ["sa.0253_managedobjectprofile_paramdata_discovery"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_param_data",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "box_discovery_param_data_conflict_resolve_policy",
            models.CharField(
                max_length=1,
                choices=[("M", "Manual"), ("D", "Prefer Discovery"), ("O", "Prefer Object")],
                default="O",
            ),
        )
