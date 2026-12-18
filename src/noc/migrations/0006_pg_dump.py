# ----------------------------------------------------------------------
# pg_dump
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["main.0003_pg_dump"]

    def migrate(self) -> None:
        pass
