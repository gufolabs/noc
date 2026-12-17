# ----------------------------------------------------------------------
# eventclassificationrule action
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["fm.0019_eventclassificationrule_action"]

    def migrate(self) -> None:
        self.db.add_column(
            "fm_eventclassificationrule",
            "action",
            models.CharField(
                max_length=1,
                choices=[("A", "Make Active"), ("C", "Close"), ("D", "Drop")],
                default="A",
            ),
        )
        self.db.execute("UPDATE fm_eventclassificationrule SET action='D' WHERE drop_event=TRUE")
