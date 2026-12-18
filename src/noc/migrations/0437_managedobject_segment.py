# ----------------------------------------------------------------------
# managedobject segment
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the segment reference to managed objects.

    Add a network segment reference to managed objects.
    """

    aliases = ["sa.0095_managedobject_segment"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "segment", DocumentReferenceField("self", null=True, blank=True)
        )
        self.db.create_index("sa_managedobject", ["segment"], unique=False)
