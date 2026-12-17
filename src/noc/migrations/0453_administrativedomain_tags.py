# ----------------------------------------------------------------------
# administrativedomain tags
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import TagsField


class Migration(BaseMigration):
    """Add tags and parents to administrative domains.

    Add the tags field and a parent reference to administrative domains.
    """

    aliases = ["sa.0111_administrativedomain_tags"]

    def migrate(self) -> None:
        AdministrativeDomain = self.db.mock_model(
            model_name="AdministrativeDomain", db_table="sa_administrativedomain"
        )
        self.db.add_column("sa_administrativedomain", "tags", TagsField(null=True, blank=True))
        self.db.add_column(
            "sa_administrativedomain",
            "parent",
            models.ForeignKey(
                AdministrativeDomain,
                null=True,
                blank=True,
                on_delete=models.CASCADE,
            ),
        )
