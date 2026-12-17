# ----------------------------------------------------------------------
# unregister rconfig
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["peer.0010_unregister_rconfig"]

    def migrate(self) -> None:
        pass
