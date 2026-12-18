# ----------------------------------------------------------------------
# person type
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the person type field.

    Add the person or role type field to person records.
    """

    aliases = ["peer.0035_person_type"]

    def migrate(self) -> None:
        self.db.add_column(
            "peer_person",
            "type",
            models.CharField(max_length=1, default="P", choices=[("P", "Person"), ("R", "Role")]),
        )
