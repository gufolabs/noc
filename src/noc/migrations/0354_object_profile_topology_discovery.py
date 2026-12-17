# ----------------------------------------------------------------------
# managedobjectprofile topology discovery
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the topology discovery settings to profiles.

    Add the LLDP, CDP, FDP and STP topology discovery settings to managed
    object profiles.
    """

    aliases = ["sa.0055_object_profile_topology_discovery"]
    d_types = ["lldp", "cdp", "fdp", "stp"]

    def migrate(self) -> None:
        for d in self.d_types:
            self.db.add_column(
                "sa_managedobjectprofile",
                f"enable_{d}_discovery",
                models.BooleanField(default=True),
            )
            self.db.add_column(
                "sa_managedobjectprofile",
                f"{d}_discovery_min_interval",
                models.IntegerField(default=600),
            )
            self.db.add_column(
                "sa_managedobjectprofile",
                f"{d}_discovery_max_interval",
                models.IntegerField(default=86400),
            )
