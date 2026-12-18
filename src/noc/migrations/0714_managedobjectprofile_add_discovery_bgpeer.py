# ----------------------------------------------------------------------
# managedobjectprofile bgppeer
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the BGP peer discovery settings.

    Add the BGP peer discovery and periodic peer status discovery settings to
    managed object profiles.
    """

    aliases = ["sa.0261_managedobjectprofile_add_discovery_bgpeer"]

    def migrate(self) -> None:
        # Box
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_box_discovery_bgppeer",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "bgpeer_discovery_policy",
            models.CharField(
                max_length=1,
                choices=[
                    ("s", "Script"),
                    ("S", "Script, ConfDB"),
                    ("C", "ConfDB, Script"),
                    ("c", "ConfDB"),
                ],
                default="c",
            ),
        )
        PeerProfile = self.db.mock_model(model_name="PeerProfile", db_table="peer_peerprofile")
        self.db.add_column(
            "sa_managedobjectprofile",
            "bgppeer_profile",
            models.ForeignKey(
                PeerProfile,
                blank=True,
                null=True,
                on_delete=models.CASCADE,
            ),
        )
        # Peer Status
        self.db.add_column(
            "sa_managedobjectprofile",
            "enable_periodic_discovery_peerstatus",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "periodic_discovery_peerstatus_interval",
            models.IntegerField(default=0),
        )
