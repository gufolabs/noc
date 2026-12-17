# ----------------------------------------------------------------------
# pyrule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["fm.0031_rule"]

    def migrate(self) -> None:
        PyRule = self.db.mock_model(model_name="PyRule", db_table="main_pyrule")
        self.db.add_column(
            "fm_eventclass",
            "rule",
            models.ForeignKey(PyRule, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.add_column(
            "fm_eventpostprocessingrule",
            "rule",
            models.ForeignKey(PyRule, null=True, blank=True, on_delete=models.CASCADE),
        )
        self.db.delete_column("fm_eventclass", "trigger")
