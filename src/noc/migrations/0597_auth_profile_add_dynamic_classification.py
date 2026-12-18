# ----------------------------------------------------------------------
# Auth Profile dynamic classification policy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the dynamic classification to auth profiles.

    Add the dynamic classification policy and match rules to auth profiles.
    """

    aliases = ["sa.0235_auth_profile_add_dynamic_classification"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_authprofile",
            "dynamic_classification_policy",
            models.CharField(
                max_length=1,
                choices=[("D", "Disable"), ("R", "By Rule"), ("U", "By Username/SNMP RO")],
                default="R",
            ),
        )
        self.db.add_column(
            "sa_authprofile",
            "match_rules",
            models.JSONField(null=True, blank=True, default=lambda: "[]"),
        )
