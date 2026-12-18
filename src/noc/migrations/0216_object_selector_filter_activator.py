# ----------------------------------------------------------------------
# object selector filter activator
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the filter_activator reference to selectors.

    Add the filter_activator reference to the managed object selector table.
    """

    aliases = ["sa.0017_object_selector_filter_activator"]

    def migrate(self) -> None:
        Activator = self.db.mock_model(model_name="Activator", db_table="sa_activator")
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_activator",
            models.ForeignKey(
                Activator,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
