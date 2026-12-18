# ----------------------------------------------------------------------
# managedobjectprofile level
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the management level to profiles.

    Add the default management level to managed object profiles.
    """

    aliases = ["sa.0093_objectprofile_level"]

    def migrate(self) -> None:
        self.db.add_column("sa_managedobjectprofile", "level", models.IntegerField(default=25))
