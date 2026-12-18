# ----------------------------------------------------------------------
# maintainer password
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Replace the maintainer auth field with a password.

    Replace the auth field of maintainers with a password field.
    """

    aliases = ["peer.0027_maintainer_password"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_maintainer",
            "password",
            models.CharField(max_length=64, null=True, blank=True),
        )
        self.db.delete_column("peer_maintainer", "auth")
