# ----------------------------------------------------------------------
# sa managedobjectprofile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Create the managed object profile table.

    Create the managed object profile table with per-profile monitoring, config
    polling and discovery settings.
    """

    aliases = ["sa.0048_sa_managedobjectprofile"]

    def migrate(self) -> None:
        Style = self.db.mock_model(model_name="Style", db_table="main_style")
        self.db.create_table(
            "sa_managedobjectprofile",
            (
                ("id", models.AutoField(primary_key=True)),
                ("name", models.CharField(max_length=64, unique=True)),
                ("description", models.TextField(blank=True, null=True)),
                (
                    "style",
                    models.ForeignKey(Style, blank=True, null=True, on_delete=models.CASCADE),
                ),
                # Name restrictions
                # Regular expression to check name format
                (
                    "name_template",
                    models.CharField(max_length=256, blank=True, null=True),
                ),
                # @todo: Name validation function
                # FM settings
                ("enable_ping", models.BooleanField(default=True)),
                # Host down alarm severity
                # Default impact is MAJOR/4000
                ("down_severity", models.IntegerField(default=4000)),
                # Config polling
                (
                    "enable_config_polling",
                    models.BooleanField(default=True),
                ),
                (
                    "config_polling_min_interval",
                    models.IntegerField(default=600),
                ),
                (
                    "config_polling_max_interval",
                    models.IntegerField(default=86400),
                ),
                # Discovery settings
                # Version inventory
                (
                    "enable_version_inventory",
                    models.BooleanField(default=True),
                ),
                (
                    "version_inventory_min_interval",
                    models.IntegerField(default=600),
                ),
                (
                    "version_inventory_max_interval",
                    models.IntegerField(default=86400),
                ),
                # Interface discovery
                (
                    "enable_interface_discovery",
                    models.BooleanField(default=True),
                ),
                (
                    "interface_discovery_min_interval",
                    models.IntegerField(default=600),
                ),
                (
                    "interface_discovery_max_interval",
                    models.IntegerField(default=86400),
                ),
                # IP discovery
                ("enable_ip_discovery", models.BooleanField(default=True)),
                (
                    "ip_discovery_min_interval",
                    models.IntegerField(default=600),
                ),
                (
                    "ip_discovery_max_interval",
                    models.IntegerField(default=86400),
                ),
                # Prefix discovery
                (
                    "enable_prefix_discovery",
                    models.BooleanField(default=True),
                ),
                (
                    "prefix_discovery_min_interval",
                    models.IntegerField(default=600),
                ),
                (
                    "prefix_discovery_max_interval",
                    models.IntegerField(default=86400),
                ),
                # MAC discovery
                ("enable_mac_discovery", models.BooleanField(default=True)),
                (
                    "mac_discovery_min_interval",
                    models.IntegerField(default=600),
                ),
                (
                    "mac_discovery_max_interval",
                    models.IntegerField(default=86400),
                ),
            ),
        )
