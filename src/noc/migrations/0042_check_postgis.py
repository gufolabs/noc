# ---------------------------------------------------------------------
# Dumb stub
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["gis.0001_check_postgis"]

    def migrate(self) -> None:
        pass
