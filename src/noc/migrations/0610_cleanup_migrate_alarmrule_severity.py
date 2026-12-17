# ----------------------------------------------------------------------
# Cleanup AlarmClass Severities to Labels
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Delete the migrated severity alarm rules.

    Delete migrated severity alarm rules in MongoDB that still carry the legacy
    severity action setting.
    """

    aliases = ["fm.0060_cleanup_migrate_alarmrule_severity"]

    def migrate(self) -> None:
        self.mongo_db["alarmrules"].delete_many(
            {"actions.severity": {"$exists": True}, "match.labels": {"$ne": []}},
        )
