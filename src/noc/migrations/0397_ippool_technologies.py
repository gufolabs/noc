# ---------------------------------------------------------------------
# ippool technologies
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import TextArrayField


class Migration(BaseMigration):
    aliases = ["ip.0030_ippool_technologies"]

    def migrate(self) -> None:
        self.db.add_column("ip_ippool", "technologies", TextArrayField(default=["IPoE"]))
