# ----------------------------------------------------------------------
# as name and routes maintainer
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add as_name and routes_maintainer to AS records.

    Add the as_name and routes_maintainer fields to the peer_as table.
    """

    aliases = ["peer.0024_as_name_and_routes_maintainer"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_as", "as_name", models.CharField(max_length=64, null=True, blank=True)
        )
        Maintainer = self.db.mock_model(model_name="Maintainer", db_table="peer_maintainer")
        self.db.add_column(
            "peer_as",
            "routes_maintainer",
            models.ForeignKey(
                Maintainer,
                null=True,
                blank=True,
                related_name="routes_maintainer",
                on_delete=models.CASCADE,
            ),
        )
