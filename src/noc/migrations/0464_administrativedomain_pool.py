# ----------------------------------------------------------------------
# administrativedomain pool
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the default pool to administrative domains.

    Add a default pool reference to administrative domains.
    """

    aliases = ["sa.0122_administrativedomain_pool"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_administrativedomain",
            "default_pool",
            DocumentReferenceField("self", null=True, blank=True),
        )
        self.db.create_index("sa_administrativedomain", ["default_pool"], unique=False)
