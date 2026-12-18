# ----------------------------------------------------------------------
# managedobjectselector filter_object_profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the object profile filter to selectors.

    Add an object profile filter reference to managed object selectors.
    """

    aliases = ["sa.0056_managedobjectselecter_filter_object_profile"]

    def migrate(self) -> None:
        ManagedObjectProfile = self.db.mock_model(
            model_name="ManagedObjectProfile", db_table="sa_managedobjectprofile"
        )
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_object_profile",
            models.ForeignKey(
                ManagedObjectProfile,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
