# ----------------------------------------------------------------------
# rename rr type is_visible
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["dns.0023_rename_rr_type_is_visible"]

    def migrate(self) -> None:
        self.db.rename_column("dns_dnszonerecordtype", "is_visible", "is_active")
