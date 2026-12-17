# ----------------------------------------------------------------------
# Add Resource Group to ObjectNotification and ResourceGroup
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add resource groups to notifications and snippets.

    Add the resource group column to object notifications and command snippets.
    """

    aliases = ["sa.0218_command_snippet_obj_notification_resource_group"]

    def migrate(self) -> None:
        self.db.add_column(
            "sa_objectnotification",
            "resource_group",
            models.CharField(max_length=64, null=True, blank=True),
        )
        self.db.add_column(
            "sa_commandsnippet",
            "resource_group",
            models.CharField(max_length=64, null=True, blank=True),
        )
