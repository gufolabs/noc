# ----------------------------------------------------------------------
# managedobjectprofile ping
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the ping settings to profiles.

    Add the ping policy, size, count and timeout settings to managed object
    profiles.
    """

    aliases = ["sa.0149_managed_object_ping_settings"]

    def migrate(self) -> None:
        # Profile settings
        self.db.add_column(
            "sa_managedobjectprofile",
            "ping_policy",
            models.CharField(
                max_length=1,
                choices=[("f", "First Success"), ("a", "All Successes")],
                default="f",
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "ping_size",
            models.IntegerField(default=64),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "ping_count",
            models.IntegerField(default=3),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "ping_timeout_ms",
            models.IntegerField(default=1000),
        )
