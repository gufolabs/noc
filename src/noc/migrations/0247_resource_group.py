# ----------------------------------------------------------------------
# Add Resource Group to event/alarm class trigger
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add resource groups to event and alarm triggers.

    Add the resource_group field to the event and alarm trigger tables.
    """

    aliases = ["fm.0048_resource_group"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_alarmtrigger",
            "resource_group",
            models.CharField(max_length=64, null=True, blank=True),
        )
        self.db.add_column(
            "fm_eventtrigger",
            "resource_group",
            models.CharField(max_length=64, null=True, blank=True),
        )
