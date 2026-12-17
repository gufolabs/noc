# ---------------------------------------------------------------------
# Set .state
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Set the default state on virtual circuits.

    Set the default resource state on all virtual circuit rows.
    """

    aliases = ["vc.0019_vc_default_state"]

    def migrate(self) -> None:
        # Get default resource state id
        r = self.db.execute("SELECT id FROM main_resourcestate WHERE is_default = true")
        if len(r) != 1:
            msg = "Cannot get default state"
            raise Exception(msg)
        ds = r[0][0]
        # Set up default state
        self.db.execute("UPDATE vc_vc SET state_id = %s", [ds])
