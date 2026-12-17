# ----------------------------------------------------------------------
# bookmarks
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the IPv4 block bookmark table.

    Create the IPv4 block bookmark table with a unique user-prefix constraint.
    """

    aliases = ["ip.0011_bookmarks"]

    def migrate(self) -> None:
        IPv4Block = self.db.mock_model(model_name="IPv4Block", db_table="ip_ipv4block")
        User = self.db.mock_model(model_name="User", db_table="auth_user")
        # Adding model 'IPv4BlockBookmark'
        self.db.create_table(
            "ip_ipv4blockbookmark",
            (
                ("id", models.AutoField(primary_key=True)),
                ("user", models.ForeignKey(User, on_delete=models.CASCADE)),
                (
                    "prefix",
                    models.ForeignKey(IPv4Block, on_delete=models.CASCADE),
                ),
            ),
        )

        # Creating unique_together for [user,prefix]
        self.db.create_index("ip_ipv4blockbookmark", ["user_id", "prefix_id"], unique=True)
