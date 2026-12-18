# ----------------------------------------------------------------------
# ManagedObjectProfile config mirror settings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the BEEF settings to profiles.

    Add BEEF storage, path template and policy settings to managed object
    profiles.
    """

    aliases = ["sa.0180_managedobjectprofile_beef"]

    def migrate(self) -> None:
        Template = self.db.mock_model(model_name="Template", db_table="main_template")

        self.db.add_column(
            "sa_managedobjectprofile",
            "beef_storage",
            DocumentReferenceField("main.ExtStorage", null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "beef_path_template",
            models.ForeignKey(
                Template,
                blank=True,
                null=True,
                on_delete=models.CASCADE,
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "beef_policy",
            models.CharField(
                max_length=1,
                choices=[("D", "Disable"), ("A", "Always"), ("C", "Change")],
                default="D",
            ),
        )
