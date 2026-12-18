# ----------------------------------------------------------------------
# vc domain selector
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add object selectors to VC domains.

    Add a managed object selector reference to VC domains.
    """

    aliases = ["vc.0014_vc_domain_selector"]

    def migrate(self) -> None:
        ManagedObjectSelector = self.db.mock_model(
            model_name="ManagedObjectSelector", db_table="sa_managedobjectselector"
        )
        self.db.add_column(
            "vc_vcdomain",
            "selector",
            models.ForeignKey(
                ManagedObjectSelector,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
