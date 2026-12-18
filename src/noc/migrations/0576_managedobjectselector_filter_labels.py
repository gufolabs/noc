# ----------------------------------------------------------------------
# Migrate ManagedObjectSelect filter labels
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db.models import CharField

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the selector filter tags with labels.

    Replace the filter_tags column of managed object selectors with a
    filter_labels array and a GIN index.
    """

    aliases = ["sa.0214_managedobjectselector_filter_labels"]

    def migrate(self) -> None:
        # Create labels fields
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_labels",
            ArrayField(CharField(max_length=250), null=True, blank=True, default=lambda: "{}"),
        )
        self.db.execute(
            """
            UPDATE sa_managedobjectselector
            SET filter_labels = filter_tags
            WHERE filter_tags is not NULL and filter_tags <> '{}'
            """
        )
        self.db.delete_column(
            "sa_managedobjectselector",
            "filter_tags",
        )
        self.db.execute(
            'CREATE INDEX x_sa_managedobjectselector_labels ON "sa_managedobjectselector" USING GIN("filter_labels")'
        )
