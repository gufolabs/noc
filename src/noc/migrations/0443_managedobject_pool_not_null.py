# ----------------------------------------------------------------------
# managedobject pool not null
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the pool reference mandatory.

    Make the pool reference mandatory on managed objects.
    """

    aliases = ["sa.0101_managedobject_pool_not_null"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_managedobject ALTER pool SET NOT NULL")
