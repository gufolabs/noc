# ----------------------------------------------------------------------
# vcbindfilter afi
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the AFI field to VC bind filters.

    Add the AFI field to VC bind filters.
    """

    aliases = ["vc.0013_vcbindfilter_afi"]

    def migrate(self) -> None:
        self.db.add_column(
            "vc_vcbindfilter",
            "afi",
            models.CharField(max_length=1, choices=[("4", "IPv4"), ("6", "IPv6")], default="4"),
        )
