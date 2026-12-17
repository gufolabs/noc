# ----------------------------------------------------------------------
# drop dns server type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["dns.0011_drop_dns_server_type"]

    def migrate(self) -> None:
        pass
