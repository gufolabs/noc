# ---------------------------------------------------------------------
# AS.project and Peer.project
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add project references to AS numbers and peers.

    Add a project record reference to AS numbers and peers.
    """

    aliases = ["peer.0038_project"]

    def migrate(self) -> None:
        # Create .project
        Project = self.db.mock_model(model_name="Project", db_table="project_project")
        for t in ("peer_as", "peer_peer"):
            self.db.add_column(
                t,
                "project",
                models.ForeignKey(Project, null=True, blank=True, on_delete=models.CASCADE),
            )
