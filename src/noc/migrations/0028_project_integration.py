# ----------------------------------------------------------------------
# project integration
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add remote system fields to projects.

    Add the remote_system, remote_id and bi_id columns to the project_project
    table for integration with remote systems.
    """

    aliases = ["project.0003_project_integration"]

    def migrate(self) -> None:
        # Project
        self.db.add_column(
            "project_project",
            "remote_system",
            DocumentReferenceField("self", null=True, blank=True),
        )
        self.db.add_column(
            "project_project", "remote_id", models.CharField(max_length=64, null=True, blank=True)
        )
        self.db.add_column(
            "project_project", "bi_id", models.BigIntegerField(null=True, blank=True)
        )
