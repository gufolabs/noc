# ----------------------------------------------------------------------
# managedobject profile not null
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Make the object profile reference mandatory.

    Make the managed object profile reference mandatory on managed objects.
    """

    aliases = ["sa.0052_sa_managedobject_profile_not_null"]

    def migrate(self) -> None:
        self.db.execute("ALTER TABLE sa_managedobject ALTER object_profile_id SET NOT NULL")
