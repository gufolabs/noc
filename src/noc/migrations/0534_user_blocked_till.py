# ----------------------------------------------------------------------
# Restore User.blocked_till
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db.models import DateTimeField

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the blocked_till and failed_history columns.

    Add the blocked_till and failed_history columns to user accounts.
    """

    aliases = ["aaa.0011_user_blocked_till"]

    def migrate(self) -> None:
        self.db.add_column("auth_user", "blocked_till", DateTimeField(blank=True, null=True))
        self.db.add_column(
            "auth_user", "failed_history", ArrayField(DateTimeField(), blank=True, null=True)
        )
