# ----------------------------------------------------------------------
# managedobjectprofile report_ping_rtt
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0118_managed_object_profile_report_rtt"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "report_ping_rtt",
            models.BooleanField(default=False),
        )
