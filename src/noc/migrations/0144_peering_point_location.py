# ----------------------------------------------------------------------
# peering point location
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the location field to peering points.

    Add the location field to the peer_peeringpoint table.
    """

    aliases = ["peer.0008_peering_point_location"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_peeringpoint",
            "location",
            models.CharField(max_length=64, blank=True, null=True),
        )
