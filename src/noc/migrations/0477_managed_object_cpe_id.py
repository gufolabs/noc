# ----------------------------------------------------------------------
# managedobject cpe_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the CPE identifier fields to managed objects.

    Add the local and global CPE identifier fields to managed objects with
    indexes.
    """

    aliases = ["sa.0135_managed_object_cpe_id"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobject",
            "local_cpe_id",
            models.CharField(max_length=128, null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobject",
            "global_cpe_id",
            models.CharField(max_length=128, null=True, blank=True),
        )
        self.db.create_index("sa_managedobject", ["local_cpe_id"], unique=False)
        self.db.create_index("sa_managedobject", ["global_cpe_id"], unique=True)
