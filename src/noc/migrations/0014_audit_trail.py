# ----------------------------------------------------------------------
# audit trail
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the main_audittrail table.

    Create the main_audittrail table recording user create, modify and delete
    operations.
    """

    aliases = ["main.0011_audit_trail"]

    def migrate(self) -> None:
        # Mock Models
        User = self.db.mock_model(model_name="User", db_table="auth_user")

        # Model 'AuditTrail'
        self.db.create_table(
            "main_audittrail",
            (
                ("id", models.AutoField(primary_key=True, auto_created=True)),
                ("user", models.ForeignKey(User, on_delete=models.CASCADE)),
                ("timestamp", models.DateTimeField(auto_now=True)),
                ("model", models.CharField(max_length=128)),
                ("db_table", models.CharField(max_length=128)),
                (
                    "operation",
                    models.CharField(
                        max_length=1,
                        choices=[("C", "Create"), ("M", "Modify"), ("D", "Delete")],
                    ),
                ),
                ("subject", models.CharField(max_length=256)),
                ("body", models.TextField()),
            ),
        )
