# ----------------------------------------------------------------------
# rule drop event
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the drop_event flag to classification rules.

    Add the drop_event flag to the fm_eventclassificationrule table.
    """

    aliases = ["fm.0006_rule_drop_event"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_eventclassificationrule",
            "drop_event",
            models.BooleanField(default=False),
        )
