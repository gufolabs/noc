# ----------------------------------------------------------------------
# initial
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the peering tables.

    Create the LIR, AS, ASSet, PeeringPointType, PeeringPoint, PeerGroup and
    Peer tables for the peering application.
    """

    aliases = ["peer.0001_initial"]

    def migrate(self) -> None:
        # Model 'LIR'
        self.db.create_table(
            "peer_lir",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(unique=True, max_length=64)),
            ),
        )

        # Mock Models
        LIR = self.db.mock_model(model_name="LIR", db_table="peer_lir")

        # Model 'AS'
        self.db.create_table(
            "peer_as",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("lir", models.ForeignKey(LIR, on_delete=models.CASCADE)),
                ("asn", models.IntegerField(unique=True)),
                ("description", models.CharField(max_length=64)),
                ("rpsl_header", models.TextField(null=True, blank=True)),
                ("rpsl_footer", models.TextField(null=True, blank=True)),
            ),
        )
        # Model 'ASSet'
        self.db.create_table(
            "peer_asset",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=32, unique=True)),
                ("description", models.CharField(max_length=64)),
                ("members", models.TextField(null=True, blank=True)),
                ("rpsl_header", models.TextField(null=True, blank=True)),
                ("rpsl_footer", models.TextField(null=True, blank=True)),
            ),
        )
        # Model 'PeeringPointType'
        self.db.create_table(
            "peer_peeringpointtype",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=32, unique=True)),
            ),
        )

        # Mock Models
        PeeringPointType = self.db.mock_model(
            model_name="PeeringPointType", db_table="peer_peeringpointtype"
        )

        # Model 'PeeringPoint'
        self.db.create_table(
            "peer_peeringpoint",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("hostname", models.CharField(max_length=64, unique=True)),
                (
                    "router_id",
                    models.GenericIPAddressField(unique=True, protocol="IPv4"),
                ),
                (
                    "type",
                    models.ForeignKey(PeeringPointType, on_delete=models.CASCADE),
                ),
                (
                    "communities",
                    models.CharField(max_length=128, blank=True, null=True),
                ),
            ),
        )
        # Model 'PeerGroup'
        self.db.create_table(
            "peer_peergroup",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=32, unique=True)),
                ("description", models.CharField(max_length=64)),
                (
                    "communities",
                    models.CharField(max_length=128, blank=True, null=True),
                ),
                ("max_prefixes", models.IntegerField(default=100)),
            ),
        )

        # Mock Models
        PeerGroup = self.db.mock_model(model_name="PeerGroup", db_table="peer_peergroup")
        PeeringPoint = self.db.mock_model(model_name="PeeringPoint", db_table="peer_peeringpoint")
        AS = self.db.mock_model(model_name="AS", db_table="peer_as")

        # Model 'Peer'
        self.db.create_table(
            "peer_peer",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "peer_group",
                    models.ForeignKey(PeerGroup, on_delete=models.CASCADE),
                ),
                (
                    "peering_point",
                    models.ForeignKey(PeeringPoint, on_delete=models.CASCADE),
                ),
                (
                    "local_asn",
                    models.ForeignKey(AS, on_delete=models.CASCADE),
                ),
                ("local_ip", models.GenericIPAddressField(protocol="IPv4")),
                ("remote_asn", models.IntegerField()),
                ("remote_ip", models.GenericIPAddressField(protocol="IPv4")),
                ("import_filter", models.CharField(max_length=64)),
                ("local_pref", models.IntegerField(null=True, blank=True)),
                ("export_filter", models.CharField(max_length=64)),
                (
                    "description",
                    models.CharField(max_length=64, null=True, blank=True),
                ),
                ("tt", models.IntegerField(blank=True, null=True)),
                (
                    "communities",
                    models.CharField(max_length=128, blank=True, null=True),
                ),
                ("max_prefixes", models.IntegerField(default=100)),
            ),
        )
