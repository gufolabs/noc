# ----------------------------------------------------------------------
# administrative domain
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    aliases = ["sa.0124_enlarge_administrative_domain"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_administrativedomain ALTER name TYPE VARCHAR(255)")
