# ----------------------------------------------------------------------
# managedobject rules
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the config filter rule to managed objects.

    Add the config filter and config validation PyRule references to managed
    objects.
    """

    aliases = ["sa.0031_management_object_rules"]

    def migrate(self) -> None:
        PyRule = self.db.mock_model(model_name="PyRule", db_table="main_pyrule")
        self.db.add_column(
            "sa_managedobject",
            "config_filter_rule",
            models.ForeignKey(
                PyRule,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "config_validation_rule",
            models.ForeignKey(
                PyRule,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
