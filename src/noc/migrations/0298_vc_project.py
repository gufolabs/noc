# ---------------------------------------------------------------------
# VC.project
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Convert the VC project field to a reference.

    Replace the project text field of virtual circuits with a project record
    reference.
    """

    aliases = ["vc.0023_vc_project"]

    def migrate(self) -> None:
        # Create .state
        Project = self.db.mock_model(model_name="Project", db_table="project_project")
        self.db.add_column(
            "vc_vc",
            "project",
            models.ForeignKey(Project, null=True, blank=True, on_delete=models.CASCADE),
        )
