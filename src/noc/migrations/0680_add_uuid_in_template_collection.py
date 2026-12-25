# ----------------------------------------------------------------------
# Add UUID in Template collections
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import uuid

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the uuid column to templates.

    Add and initialize the uuid column of the template table.
    """

    aliases = ["main.0073_add_uuid_in_template_collection"]

    def migrate(self) -> None:
        self.db.add_column("main_template", "uuid", models.UUIDField(null=True))

        for (id,) in self.db.execute("SELECT id FROM main_template"):
            u = str(uuid.uuid4())
            self.db.execute(
                "UPDATE main_template SET uuid=%s WHERE id =%s and uuid IS NULL", [u, id]
            )
