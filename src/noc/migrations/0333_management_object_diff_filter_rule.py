# ----------------------------------------------------------------------
# managedobject diff filter rule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the config diff filter rule.

    Add the config diff filter PyRule reference to managed objects.
    """

    aliases = ["sa.0034_management_object_diff_filter_rule"]

    def migrate(self) -> None:
        PyRule = self.db.mock_model(model_name="PyRule", db_table="main_pyrule")
        self.db.add_column(
            "sa_managedobject",
            "config_diff_filter_rule",
            models.ForeignKey(
                PyRule,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
