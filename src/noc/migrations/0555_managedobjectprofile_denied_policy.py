# ----------------------------------------------------------------------
# ManagedObjectProfile.denied_firmware_policy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the platform and firmware policies.

    Add the new platform creation policy to profiles and the denied firmware
    policy to profiles and managed objects.
    """

    aliases = ["sa.0193_managedobjectprofile_denied_policy"]

    def migrate(self) -> None:
        # ManagedObjectProfile
        self.db.add_column(
            "sa_managedobjectprofile",
            "new_platform_creation_policy",
            models.CharField(
                max_length=1,
                choices=[("C", "Create"), ("A", "Alarm")],
                default="C",
            ),
        )
        self.db.add_column(
            "sa_managedobjectprofile",
            "denied_firmware_policy",
            models.CharField(
                max_length=1,
                choices=[
                    ("I", "Ignore"),
                    ("s", "Ignore&Stop"),
                    ("A", "Raise Alarm"),
                    ("S", "Raise Alarm&Stop"),
                ],
                default="I",
            ),
        )
        # ManagedObject
        self.db.add_column(
            "sa_managedobject",
            "denied_firmware_policy",
            models.CharField(
                max_length=1,
                choices=[
                    ("P", "Profile"),
                    ("I", "Ignore"),
                    ("s", "Ignore&Stop"),
                    ("A", "Raise Alarm"),
                    ("S", "Raise Alarm&Stop"),
                ],
                default="P",
            ),
        )
