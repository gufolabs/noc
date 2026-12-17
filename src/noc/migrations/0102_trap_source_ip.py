# ----------------------------------------------------------------------
# trap source ip
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add trap source fields to configs.

    Add the trap_source_ip and trap_community columns to the cm_config table.
    """

    aliases = ["cm.0010_trap_source_ip"]

    def migrate(self) -> None:
        self.db.add_column(
            "cm_config",
            "trap_source_ip",
            models.GenericIPAddressField(blank=True, null=True, protocol="IPv4"),
        )
        self.db.add_column(
            "cm_config",
            "trap_community",
            models.CharField(blank=True, null=True, max_length=64),
        )
