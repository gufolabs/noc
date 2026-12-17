# ----------------------------------------------------------------------
# peering point lg url
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the lg_rcmd field to peering points.

    Add the lg_rcmd field to the peer_peeringpoint table.
    """

    aliases = ["peer.0007_peering_point_lg_url"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_peeringpoint",
            "lg_rcmd",
            models.CharField(max_length=128, blank=True, null=True),
        )
