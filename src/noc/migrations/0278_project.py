# ---------------------------------------------------------------------
# VRF, Prefix, IP project
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert IP project fields to references.

    Replace the project text fields of IP tables with references to project
    records.
    """

    aliases = ["ip.0025_project"]

    def migrate(self) -> None:
        # Create .state
        Project = self.db.mock_model(model_name="Project", db_table="project_project")
        for t in ["ip_vrf", "ip_prefix", "ip_address"]:
            self.db.add_column(
                t,
                "project",
                models.ForeignKey(Project, null=True, blank=True, on_delete=models.CASCADE),
            )
