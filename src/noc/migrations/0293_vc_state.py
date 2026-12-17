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
    """Add resource states to virtual circuits.

    Add a resource state reference to virtual circuits.
    """

    aliases = ["vc.0018_vc_state"]

    def migrate(self) -> None:
        # Create .state
        ResourceState = self.db.mock_model(
            model_name="ResourceState", db_table="main_resourcestate"
        )
        self.db.add_column(
            "vc_vc",
            "state",
            models.ForeignKey(ResourceState, null=True, blank=True, on_delete=models.CASCADE),
        )
