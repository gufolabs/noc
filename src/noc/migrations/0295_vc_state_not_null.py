# ---------------------------------------------------------------------
# Set .state NOT NULL
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the VC resource state mandatory.

    Make the resource state reference mandatory on virtual circuits.
    """

    aliases = ["vc.0020_vc_state_not_null"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE vc_vc ALTER state_id SET NOT NULL")
