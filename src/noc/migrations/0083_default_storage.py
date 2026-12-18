# ----------------------------------------------------------------------
# default storage
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["pm.0002_default_storage"]

    def migrate(self) -> None:
        pass  # Deprecated
