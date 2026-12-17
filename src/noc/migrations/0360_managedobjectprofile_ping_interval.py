# ----------------------------------------------------------------------
# managedobjectprofile ping interval
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0061_managedobjectprofile_ping_interval"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "ping_interval",
            models.IntegerField(default=60),
        )
