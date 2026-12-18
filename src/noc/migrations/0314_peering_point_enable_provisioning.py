# ----------------------------------------------------------------------
# peering point enable provisioning
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add prefix list provisioning to peering points.

    Add the prefix list provisioning flag and notification group to peering
    points.
    """

    aliases = ["peer.0029_peering_point_enable_provisioning"]

    def migrate(self) -> None:
        NotificationGroup = self.db.mock_model(
            model_name="NotificationGroup", db_table="main_notificationgroup"
        )
        self.db.add_column(
            "peer_peeringpoint",
            "enable_prefix_list_provisioning",
            models.BooleanField(default=False),
        )
        self.db.add_column(
            "peer_peeringpoint",
            "prefix_list_notification_group",
            models.ForeignKey(
                NotificationGroup,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
