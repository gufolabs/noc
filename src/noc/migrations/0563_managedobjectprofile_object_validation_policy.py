# ----------------------------------------------------------------------
# ManagedObjectProfile.object_validation_policy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the object validation policy.

    Add the object validation policy reference to managed object profiles.
    """

    aliases = ["sa.0201_managedobjectprofile_object_validation_policy"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "object_validation_policy",
            DocumentReferenceField("cm.ObjectValidationPolicy", null=True, blank=True),
        )
