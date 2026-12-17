# ----------------------------------------------------------------------
# managedobjectprofile cpe_profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the CPE profile references to profiles.

    Add the CPE profile and CPE auth profile references to managed object
    profiles.
    """

    aliases = ["sa.0134_managed_object_profile_cpe_profile"]

    def migrate(self) -> None:
        ManagedObjectProfile = self.db.mock_model(
            model_name="ManagedObjectProfile", db_table="sa_managedobjectprofile"
        )
        AuthProfile = self.db.mock_model(model_name="AuthProfile", db_table="sa_authprofile")
        self.db.add_column(
            "sa_managedobjectprofile",
            "cpe_profile",
            models.ForeignKey(
                ManagedObjectProfile,
                blank=True,
                null=True,
                on_delete=models.CASCADE,
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "cpe_auth_profile",
            models.ForeignKey(
                AuthProfile,
                blank=True,
                null=True,
                on_delete=models.CASCADE,
            ),
        )
