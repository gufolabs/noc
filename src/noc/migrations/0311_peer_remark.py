# ----------------------------------------------------------------------
# peer remark
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the rpsl_remark field to peers.

    Add the rpsl_remark field to peers.
    """

    aliases = ["peer.0026_peer_remark"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_peer",
            "rpsl_remark",
            models.CharField(max_length=64, null=True, blank=True),
        )
