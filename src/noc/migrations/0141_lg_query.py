# ----------------------------------------------------------------------
# lg query
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the lifecycle query tables.

    Create the LGQueryType and LGQueryCommand tables for lifecycle management
    query commands per peering point type.
    """

    aliases = ["peer.0004_lg_query"]

    def migrate(self) -> None:
        # Model 'LGQueryType'
        self.db.create_table(
            "peer_lgquerytype",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=32, unique=True)),
            ),
        )

        # Mock Models
        PeeringPointType = self.db.mock_model(
            model_name="PeeringPointType", db_table="peer_peeringpointtype"
        )
        LGQueryType = self.db.mock_model(model_name="LGQueryType", db_table="peer_lgquerytype")

        # Model 'LGQueryCommand'
        self.db.create_table(
            "peer_lgquerycommand",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "peering_point_type",
                    models.ForeignKey(
                        PeeringPointType,
                        on_delete=models.CASCADE,
                    ),
                ),
                (
                    "query_type",
                    models.ForeignKey(LGQueryType, on_delete=models.CASCADE),
                ),
                ("command", models.CharField(max_length=128)),
            ),
        )
        self.db.create_index(
            "peer_lgquerycommand", ["peering_point_type_id", "query_type_id"], unique=True
        )
