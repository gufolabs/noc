# ----------------------------------------------------------------------
# bindv9
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration

NAME = "BINDv9"


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["dns.0006_type_bindv9"]

    def migrate(self) -> None:
        pass
