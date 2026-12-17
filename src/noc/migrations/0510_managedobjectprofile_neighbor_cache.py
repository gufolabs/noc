# ----------------------------------------------------------------------
# ManagedObject.neighbor_cache_ttl
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the neighbor cache TTL to profiles.

    Add the neighbor cache TTL to managed object profiles.
    """

    aliases = ["sa.0168_managedobjectprofile_neighbor_cache"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "neighbor_cache_ttl",
            models.IntegerField(default=0),
        )
