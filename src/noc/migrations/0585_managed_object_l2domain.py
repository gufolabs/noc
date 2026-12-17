# ----------------------------------------------------------------------
# managedobject l2domain
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the L2 domain reference to managed objects.

    Add the L2 domain reference to managed objects.
    """

    aliases = ["sa.0223_managed_object_l2domain"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "l2_domain", DocumentReferenceField("self", null=True, blank=True)
        )
        self.db.create_index("sa_managedobject", ["l2_domain"], unique=False)
