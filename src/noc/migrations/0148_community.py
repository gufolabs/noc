# ----------------------------------------------------------------------
# community
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party models
# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the BGP community tables.

    Create the CommunityType and Community tables for BGP communities.
    """

    aliases = ["peer.0012_community"]

    def migrate(self) -> None:
        # Model 'CommunityType'
        self.db.create_table(
            "peer_communitytype",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=32, unique=True)),
            ),
        )

        # Mock Models
        CommunityType = self.db.mock_model(
            model_name="CommunityType", db_table="peer_communitytype"
        )

        # Model 'Community'
        self.db.create_table(
            "peer_community",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("community", models.CharField(max_length=20, unique=True)),
                (
                    "type",
                    models.ForeignKey(CommunityType, on_delete=models.CASCADE),
                ),
                ("description", models.CharField(max_length=64)),
            ),
        )
