# ----------------------------------------------------------------------
# notify
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add notify columns to object categories.

    Add the notify_immediately and notify_delayed columns to the
    cm_objectcategory table.
    """

    aliases = ["cm.0008_notify"]

    def migrate(self) -> None:
        self.db.add_column(
            "cm_objectcategory",
            "notify_immediately",
            models.TextField(blank=True, null=True),
        )
        self.db.add_column(
            "cm_objectcategory",
            "notify_delayed",
            models.TextField(blank=True, null=True),
        )
