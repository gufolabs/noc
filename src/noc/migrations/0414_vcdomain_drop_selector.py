# ----------------------------------------------------------------------
# vcdomain drop selector
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the selector reference from VC domains.

    Remove the managed object selector reference from VC domains.
    """

    aliases = ["vc.0024_vcdomain_drop_selector"]

    def migrate(self) -> None:
        self.db.delete_column("vc_vcdomain", "selector_id")
