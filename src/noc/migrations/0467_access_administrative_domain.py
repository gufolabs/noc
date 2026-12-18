# ----------------------------------------------------------------------
# administrativedomain access
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the domain reference to access rows.

    Add an administrative domain reference to user and group access rows and
    make the selector reference nullable.
    """

    aliases = ["sa.0125_access_administrative_domain"]

    def migrate(self) -> None:
        AdministrativeDomain = self.db.mock_model(
            model_name="AdministrativeDomain", db_table="sa_administrativedomain"
        )
        for t in ("sa_useraccess", "sa_groupaccess"):
            self.db.add_column(
                t,
                "administrative_domain",
                models.ForeignKey(
                    AdministrativeDomain, null=True, blank=True, on_delete=models.CASCADE
                ),
            )
            self.db.execute(f"ALTER TABLE {t} ALTER selector_id DROP NOT NULL")
