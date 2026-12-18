# ----------------------------------------------------------------------
# event correlation rule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the fm_eventcorrelationrule table.

    Create the initial fm_eventcorrelationrule table for storing correlation
    rules as text.
    """

    aliases = ["fm.0016_event_correlation_rule"]

    def migrate(self) -> None:
        # Model 'EventCorrelationRule'
        self.db.create_table(
            "fm_eventcorrelationrule",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                ("rule", models.TextField()),
                ("description", models.TextField(null=True, blank=True)),
                ("is_builtin", models.BooleanField(default=False)),
            ),
        )
