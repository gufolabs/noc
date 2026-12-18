# ----------------------------------------------------------------------
# Create managedobject_effective_service_groups index.
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the effective groups indexes.

    Create GIN indexes on the effective service and client groups of managed
    objects and drop the legacy static group indexes.
    """

    aliases = ["sa.0259_managedobject_effective_groups_add_gin_index"]

    def migrate(self) -> None:
        self.db.execute(
            """
            CREATE INDEX CONCURRENTLY x_sa_managedobject_effective_service_groups_gin
            ON "sa_managedobject" USING GIN("effective_service_groups")
        """
        )
        self.db.execute(
            """
            CREATE INDEX CONCURRENTLY x_sa_managedobject_effective_client_groups_gin
            ON "sa_managedobject" USING GIN("effective_client_groups")
        """
        )
        self.db.execute("DROP INDEX CONCURRENTLY IF EXISTS sa_managedobject_static_client_groups")
        self.db.execute("DROP INDEX CONCURRENTLY IF EXISTS sa_managedobject_static_service_groups")
