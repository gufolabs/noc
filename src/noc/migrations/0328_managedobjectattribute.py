# ----------------------------------------------------------------------
# managedobject attribute
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the managed object attribute table.

    Create the managed object attribute key-value table with a unique object-
    key constraint.
    """

    aliases = ["sa.0029_managedobjectattribute"]

    def migrate(self) -> None:
        ManagedObject = self.db.mock_model(model_name="ManagedObject", db_table="sa_managedobject")

        # Model "MapTask"
        self.db.create_table(
            "sa_managedobjectattribute",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                (
                    "managed_object",
                    models.ForeignKey(ManagedObject, on_delete=models.CASCADE),
                ),
                ("key", models.CharField(max_length=64)),
                ("value", models.CharField(max_length=4096, blank=True, null=True)),
            ),
        )
        self.db.create_index("sa_managedobjectattribute", ["managed_object_id", "key"], unique=True)
