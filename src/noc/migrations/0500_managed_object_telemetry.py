# ----------------------------------------------------------------------
# Managed Object telemetry settings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the telemetry sampling settings.

    Add telemetry sampling policy and sample settings to managed object
    profiles and managed objects.
    """

    aliases = ["sa.0158_managed_object_telemetry"]

    def migrate(self) -> None:
        # Profile settings
        self.db.add_column(
            "sa_managedobjectprofile",
            "box_discovery_telemetry_sample",
            models.IntegerField(default=0),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "periodic_discovery_telemetry_sample",
            models.IntegerField(default=0),
        )
        # Object settings
        self.db.add_column(
            "sa_managedobject",
            "box_discovery_telemetry_policy",
            models.CharField(
                max_length=1,
                choices=[("E", "Enable"), ("D", "Disable"), ("P", "From Profile")],
                default="P",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "box_discovery_telemetry_sample",
            models.IntegerField(default=0),
        )
        self.db.add_column(
            "sa_managedobject",
            "periodic_discovery_telemetry_policy",
            models.CharField(
                max_length=1,
                choices=[("E", "Enable"), ("D", "Disable"), ("P", "From Profile")],
                default="P",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "periodic_discovery_telemetry_sample",
            models.IntegerField(default=0),
        )
