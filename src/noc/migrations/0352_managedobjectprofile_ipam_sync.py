# ----------------------------------------------------------------------
# managedobjectprofile ipam sync
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0053_managedobjectprofile_ipam_sync"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile", "sync_ipam", models.BooleanField(default=False)
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "fqdn_template",
            models.TextField(null=True, blank=True),
        )
