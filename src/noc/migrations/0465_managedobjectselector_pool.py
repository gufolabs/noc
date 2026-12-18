# ----------------------------------------------------------------------
# managedobjectselector pool
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the pool filter to selectors.

    Add a pool filter reference to managed object selectors.
    """

    aliases = ["sa.0123_managedobjectselector_pool"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectselector",
            "filter_pool",
            DocumentReferenceField("self", null=True, blank=True),
        )
        self.db.create_index("sa_managedobjectselector", ["filter_pool"], unique=False)
