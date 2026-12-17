# ----------------------------------------------------------------------
# managedobject.fm_pool
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the fault management pool to objects.

    Add the fault management pool reference to managed objects.
    """

    aliases = ["sa.0203_managedobject_fm_pool"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject", "fm_pool", DocumentReferenceField("self", null=True, blank=True)
        )
