# ----------------------------------------------------------------------
# managedobjectprofile effective labels
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the effective_labels field to managed object profiles.

    ManagedObjectProfile becomes a full label model (LabelMixin),
    which requires the effective_labels field.
    """

    aliases = ["sa.0272_managedobjectprofile_effective_labels"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "effective_labels",
            ArrayField(
                models.CharField(max_length=250), null=True, blank=True, default=lambda: "{}"
            ),
        )
