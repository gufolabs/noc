# ----------------------------------------------------------------------
# Migrate Alarm Rules int Severities to AlarmSeverity
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Placeholder migration."""

    aliases = ["fm.0057_ararm_rule_severity_to_instance"]

    def migrate(self) -> None:
        pass
