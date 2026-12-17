# ----------------------------------------------------------------------
# managedobjectprofile metrics
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import PickledField


class Migration(BaseMigration):
    """Add the metrics pickle settings to profiles.

    Add the metrics pickled configuration to managed object profiles.
    """

    aliases = ["sa.0117_managed_object_profile_metrics"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile", "metrics", PickledField(null=True, blank=True)
        )
