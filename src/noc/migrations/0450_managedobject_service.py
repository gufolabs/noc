# ----------------------------------------------------------------------
# managedobject service
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the service reference to managed objects.

    Add a service reference to managed objects.
    """

    aliases = ["sa.0108_managedobject_service"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "service", DocumentReferenceField("self", null=True, blank=True)
        )
        self.db.create_index("sa_managedobject", ["service"], unique=False)
