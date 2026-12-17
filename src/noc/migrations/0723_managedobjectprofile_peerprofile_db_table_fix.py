# ----------------------------------------------------------------------
# ManagedObjectProfile db_table Fix bgppeer
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Recreate the BGP peer profile foreign key.

    Recreate the BGP peer profile foreign key on the managed object profile
    table pointing to the correct peer profile table.
    """

    aliases = ["sa.0270_managedobjectprofile_peerprofile_db_table_fix"]

    def migrate(self) -> None:
        self.db.delete_column("sa_managedobjectprofile", "bgppeer_profile_id")
        PeerProfile = self.db.mock_model(model_name="PeerProfile", db_table="peer_peerprofile")
        self.db.add_column(
            "sa_managedobjectprofile",
            "bgppeer_profile",
            models.ForeignKey(
                PeerProfile,
                blank=True,
                null=True,
                on_delete=models.CASCADE,
            ),
        )
