# ----------------------------------------------------------------------
# managedobject controller
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the controller reference to managed objects.

    Add the controller reference and last seen timestamp to managed objects.
    """

    aliases = ["sa.0132_managed_object_controller"]

    def migrate(self) -> None:
        ManagedObject = self.db.mock_model(model_name="ManagedObject", db_table="sa_managedobject")

        self.db.add_column(
            "sa_managedobject",
            "controller",
            models.ForeignKey(
                ManagedObject,
                blank=True,
                null=True,
                on_delete=models.CASCADE,
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "last_seen",
            models.DateTimeField(blank=True, null=True),
        )
