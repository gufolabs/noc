# ----------------------------------------------------------------------
# managedobjectprofile alarm settings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the alarm settings to profiles and objects.

    Add discovery alarm policy and alarm weight settings to managed object
    profiles and managed objects.
    """

    aliases = ["sa.0148_managed_object_alarm_settings"]

    def migrate(self) -> None:
        # Profile settings
        self.db.add_column(
            "sa_managedobjectprofile",
            "box_discovery_alarm_policy",
            models.CharField(
                max_length=1,
                choices=[("E", "Enable"), ("D", "Disable")],
                default="E",
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "periodic_discovery_alarm_policy",
            models.CharField(
                max_length=1,
                choices=[("E", "Enable"), ("D", "Disable")],
                default="E",
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "box_discovery_fatal_alarm_weight",
            models.IntegerField(default=10),
        )

        self.db.add_column(
            "sa_managedobjectprofile",
            "box_discovery_alarm_weight",
            models.IntegerField(default=1),
        )

        self.db.add_column(
            "sa_managedobjectprofile",
            "periodic_discovery_fatal_alarm_weight",
            models.IntegerField(default=10),
        )

        self.db.add_column(
            "sa_managedobjectprofile",
            "periodic_discovery_alarm_weight",
            models.IntegerField(default=1),
        )

        # Object settings
        self.db.add_column(
            "sa_managedobject",
            "box_discovery_alarm_policy",
            models.CharField(
                max_length=1,
                choices=[("E", "Enable"), ("D", "Disable"), ("P", "From Profile")],
                default="P",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "periodic_discovery_alarm_policy",
            models.CharField(
                max_length=1,
                choices=[("E", "Enable"), ("D", "Disable"), ("P", "From Profile")],
                default="P",
            ),
        )
