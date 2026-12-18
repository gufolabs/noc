# ----------------------------------------------------------------------
# unregister dns
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["dns.0009_unregister_dns"]

    def migrate(self) -> None:
        pass
