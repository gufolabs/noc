# ----------------------------------------------------------------------
# managedobjectprofile report_ping_attempts
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0143_managed_object_profile_report_attempts"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "report_ping_attempts",
            models.BooleanField(default=False),
        )
