# ----------------------------------------------------------------------
# managedobject pool
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the pool reference to managed objects.

    Add a pool reference to managed objects.
    """

    aliases = ["sa.0099_managedobject_pool"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "pool", DocumentReferenceField("self", null=True, blank=True)
        )
        self.db.create_index("sa_managedobject", ["pool"], unique=False)
