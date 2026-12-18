# ----------------------------------------------------------------------
# Auth Profile dynamic classification policy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Add the SNMPv3 authentication settings.

    Add the SNMPv3 security level, username, authentication and privacy
    settings to auth profiles and managed objects.
    """

    aliases = ["sa.0254_auth_profile_add_authentication_snmp3"]

    def migrate(self) -> None:
        # Update sa_authprofile
        self.db.add_column(
            "sa_authprofile",
            "snmp_security_level",
            models.CharField(
                max_length=12,
                choices=[
                    ("Community", "Community"),
                    ("noAuthNoPriv", "noAuthNoPriv"),
                    ("authNoPriv", "authNoPriv"),
                    ("authPriv", "authPriv"),
                ],
                default="Community",
            ),
        )
        self.db.add_column(
            "sa_authprofile",
            "snmp_username",
            models.CharField(max_length=32, null=True, blank=True),
        )
        self.db.add_column(
            "sa_authprofile",
            "snmp_auth_proto",
            models.CharField(
                max_length=3,
                choices=[("MD5", "MD5"), ("SHA", "SHA")],
                default="MD5",
            ),
        )
        self.db.add_column(
            "sa_authprofile",
            "snmp_auth_key",
            models.CharField(max_length=32, null=True, blank=True),
        )
        self.db.add_column(
            "sa_authprofile",
            "snmp_priv_proto",
            models.CharField(
                max_length=3,
                choices=[("DES", "DES"), ("AES", "AES")],
                default="DES",
            ),
        )
        self.db.add_column(
            "sa_authprofile",
            "snmp_priv_key",
            models.CharField(max_length=32, null=True, blank=True),
        )
        self.db.add_column(
            "sa_authprofile",
            "snmp_ctx_name",
            models.CharField(max_length=32, null=True, blank=True),
        )

        # Update managedobjects
        self.db.add_column(
            "sa_managedobject",
            "snmp_security_level",
            models.CharField(
                max_length=12,
                choices=[
                    ("Community", "Community"),
                    ("noAuthNoPriv", "noAuthNoPriv"),
                    ("authNoPriv", "authNoPriv"),
                    ("authPriv", "authPriv"),
                ],
                default="Community",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_username",
            models.CharField(max_length=32, null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_auth_proto",
            models.CharField(
                max_length=3,
                choices=[("MD5", "MD5"), ("SHA", "SHA")],
                default="MD5",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_auth_key",
            models.CharField(max_length=32, null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_priv_proto",
            models.CharField(
                max_length=3,
                choices=[("DES", "DES"), ("AES", "AES")],
                default="DES",
            ),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_priv_key",
            models.CharField(max_length=32, null=True, blank=True),
        )
        self.db.add_column(
            "sa_managedobject",
            "snmp_ctx_name",
            models.CharField(max_length=32, null=True, blank=True),
        )
