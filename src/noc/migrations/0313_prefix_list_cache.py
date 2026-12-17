# ----------------------------------------------------------------------
# prefix list cache
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import InetArrayField


class Migration(BaseMigration):
    """Create the PrefixListCache table.

    Create the PrefixListCache table for peering point prefix lists.
    """

    aliases = ["peer.0028_prefix_list_cache"]

    def migrate(self) -> None:
        # Adding model 'PrefixListCache'
        PeeringPoint = self.db.mock_model(model_name="PeeringPoint", db_table="peer_peeringpoint")
        self.db.create_table(
            "peer_prefixlistcache",
            (
                ("id", models.AutoField(primary_key=True)),
                (
                    "peering_point",
                    models.ForeignKey(PeeringPoint, on_delete=models.CASCADE),
                ),
                ("name", models.CharField(max_length=64)),
                ("data", InetArrayField()),
                ("strict", models.BooleanField()),
                ("changed", models.DateTimeField(auto_now=True, auto_now_add=True)),
                ("pushed", models.DateTimeField(null=True, blank=True)),
            ),
        )
