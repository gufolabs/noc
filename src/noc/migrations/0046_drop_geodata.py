# ----------------------------------------------------------------------
# drop geodata
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Drop the legacy gis_geodata table.

    Drop the legacy gis_geodata PostgreSQL table after its data has been moved
    to MongoDB.
    """

    aliases = ["gis.0005_drop_geodata"]

    def migrate(self) -> None:
        self.db.execute("DROP TABLE IF EXISTS gis_geodata")
