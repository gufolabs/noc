# ---------------------------------------------------------------------
# asset project
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the project reference to assets.

    Add a project record reference to assets.
    """

    aliases = ["peer.0039_project_asset"]

    def migrate(self) -> None:
        # Create .project
        Project = self.db.mock_model(model_name="Project", db_table="project_project")
        for t in ["peer_asset"]:
            self.db.add_column(
                t,
                "project",
                models.ForeignKey(Project, null=True, blank=True, on_delete=models.CASCADE),
            )
