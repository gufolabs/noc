# ----------------------------------------------------------------------
# useraccess selector
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Point user access to managed object selectors.

    Replace the administrative domain and group references of user access with
    a managed object selector reference.
    """

    aliases = ["sa.0021_useraccess_selector"]

    def migrate(self) -> None:
        # Adding field 'UserAccess.selector'
        ManagedObjectSelector = self.db.mock_model(
            model_name="ManagedObjectSelector", db_table="sa_managedobjectselector"
        )
        self.db.add_column(
            "sa_useraccess",
            "selector",
            models.ForeignKey(
                ManagedObjectSelector,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
        self.db.delete_column("sa_useraccess", "administrative_domain_id")
        self.db.delete_column("sa_useraccess", "group_id")
