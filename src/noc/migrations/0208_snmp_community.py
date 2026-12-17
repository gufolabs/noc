# ----------------------------------------------------------------------
# snmp community
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add SNMP community fields to managed objects.

    Add the snmp_ro and snmp_rw community fields to the sa_managedobject table.
    """

    aliases = ["sa.0009_snmp_community"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject",
            "snmp_ro",
            models.CharField(blank=True, null=True, max_length=64),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_rw",
            models.CharField(blank=True, null=True, max_length=64),
        )
