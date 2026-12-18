# ----------------------------------------------------------------------
# set user is_staff
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["main.0030_set_user_is_staff"]

    def migrate(self) -> None:
        # No longer necessary
        pass
