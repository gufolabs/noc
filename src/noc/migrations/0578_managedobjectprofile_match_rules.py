# ----------------------------------------------------------------------
# Migrate ManagedObjectProfile MatchRules
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0216_managedobjectprofile_match_rules"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "match_rules",
            models.JSONField(null=True, blank=True, default=lambda: "[]"),
        )
