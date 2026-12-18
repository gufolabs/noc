# ----------------------------------------------------------------------
# object notify drop emails
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Remove emails from object notification rules.

    Remove the emails field from object notification rules and make the
    notification group reference mandatory.
    """

    aliases = ["cm.0014_object_notifify_drop_emails"]

    def migrate(self) -> None:
        self.db.delete_column("cm_objectnotify", "emails")
        self.db.execute(
            "ALTER TABLE cm_objectnotify ALTER COLUMN notification_group_id SET NOT NULL"
        )
