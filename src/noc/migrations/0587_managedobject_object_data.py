# ----------------------------------------------------------------------
# Migrate ObjectData
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db.models import IntegerField

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import ObjectIDArrayField


class Migration(BaseMigration):
    """Add the topology cache fields to managed objects.

    Add the uplinks, RCA neighbors, DLM windows and topology path cache fields
    to managed objects.
    """

    aliases = ["sa.0225_managedobject_object_data"]

    def migrate(self) -> None:
        # Create uplinks fields
        self.db.add_column(
            "sa_managedobject",
            "uplinks",
            ArrayField(IntegerField(), db_index=True, null=True, blank=True, default=lambda: "{}"),
        )
        self.db.add_column(
            "sa_managedobject",
            "rca_neighbors",
            ArrayField(IntegerField(), null=True, blank=True, default=lambda: "{}"),
        )
        self.db.add_column(
            "sa_managedobject",
            "dlm_windows",
            ArrayField(IntegerField(), null=True, blank=True, default=lambda: "{}"),
        )
        # Path cache fields
        self.db.add_column(
            "sa_managedobject",
            "adm_path",
            ArrayField(IntegerField(), null=True, blank=True, default=lambda: "{}"),
        )
        self.db.add_column(
            "sa_managedobject",
            "segment_path",
            ObjectIDArrayField(db_index=False, default="{}"),
        )
        self.db.add_column(
            "sa_managedobject",
            "container_path",
            ObjectIDArrayField(db_index=False, default="{}"),
        )
