# ----------------------------------------------------------------------
# activator drop ip
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove the IP columns from activators.

    Remove the ip and to_ip columns from activators and make the prefix table
    reference mandatory.
    """

    aliases = ["sa.0068_activator_drop_ip"]

    def migrate(self) -> None:
        self.db.delete_column("sa_activator", "ip")
        self.db.delete_column("sa_activator", "to_ip")
        self.db.execute("ALTER TABLE sa_activator ALTER prefix_table_id SET NOT NULL")
