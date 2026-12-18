# ----------------------------------------------------------------------
# activator caps
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the capability limits to activators.

    Add the minimum session and member capability limits to activators.
    """

    aliases = ["sa.0084_activator_caps"]

    def migrate(self) -> None:
        self.db.add_column("sa_activator", "min_sessions", models.IntegerField(default=0))
        self.db.add_column("sa_activator", "min_members", models.IntegerField(default=0))
