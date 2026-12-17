# ----------------------------------------------------------------------
# managedobject container
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the container reference to managed objects.

    Add a container reference to managed objects.
    """

    aliases = ["sa.0112_managedobject_container"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "container", DocumentReferenceField("self", null=True, blank=True)
        )
