# ----------------------------------------------------------------------
# filter name
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add filter names and provisioning to peering.

    Add the import and export route filter names to peers and the provisioning
    command to peering points.
    """

    aliases = ["peer.0009_filter_name"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_peer",
            "import_filter_name",
            models.CharField(max_length=64, blank=True, null=True),
        )
        self.db.add_column(
            "peer_peer",
            "export_filter_name",
            models.CharField(max_length=64, blank=True, null=True),
        )
        self.db.add_column(
            "peer_peeringpoint",
            "provision_rcmd",
            models.CharField(max_length=128, blank=True, null=True),
        )
