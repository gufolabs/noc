# ----------------------------------------------------------------------
# time pattern
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the time pattern tables.

    Create the TimePattern and TimePatternTerm tables for scheduling
    notifications by time of day.
    """

    aliases = ["main.0012_time_pattern"]

    def migrate(self) -> None:
        # Model 'TimePattern'
        self.db.create_table(
            "main_timepattern",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                ("description", models.TextField(null=True, blank=True)),
            ),
        )

        # Mock Models
        TimePattern = self.db.mock_model(model_name="TimePattern", db_table="main_timepattern")

        # Model 'TimePatternTerm'
        self.db.create_table(
            "main_timepatternterm",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "time_pattern",
                    models.ForeignKey(TimePattern, on_delete=models.CASCADE),
                ),
                ("term", models.CharField(max_length=256)),
            ),
        )
        self.db.create_index("main_timepatternterm", ["time_pattern_id", "term"], unique=True)
