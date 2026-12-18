# ----------------------------------------------------------------------
# managedobjectselector filter_managed
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the filter_managed flag to selectors.

    Add the filter_managed flag to managed object selectors.
    """

    aliases = ["sa.0087_managedobjectselector_managed"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_managed",
            models.NullBooleanField(null=True, blank=True, default=True),
        )
