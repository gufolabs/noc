# ---------------------------------------------------------------------
# VRF, Prefix, IP state
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["ip.0016_resource_state"]

    def migrate(self) -> None:
        # Create .state
        ResourceState = self.db.mock_model(
            model_name="ResourceState", db_table="main_resourcestate"
        )
        self.db.add_column(
            "ip_vrf",
            "state",
            models.ForeignKey(ResourceState, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.add_column(
            "ip_prefix",
            "state",
            models.ForeignKey(ResourceState, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.add_column(
            "ip_address",
            "state",
            models.ForeignKey(ResourceState, null=True, blank=True, on_delete=models.CASCADE),
        )
